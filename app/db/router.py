import logging
import re
from contextlib import contextmanager
from typing import Generator, Optional

from psycopg2 import pool
from psycopg2.extensions import connection as PsycopgConnection

from app.config.settings import settings
from app.db.connection import create_connection_pool

logger = logging.getLogger(__name__)

_write_pool: Optional[pool.ThreadedConnectionPool] = None
_read_pool: Optional[pool.ThreadedConnectionPool] = None

_READ_QUERY_KEYWORDS = {"SELECT", "SHOW", "EXPLAIN", "DESCRIBE"}


def _first_statement_keyword(sql: str) -> str:
    cleaned = re.sub(r"/\*.*?\*/", " ", sql, flags=re.S)
    cleaned = re.sub(r"--.*?$", " ", cleaned, flags=re.M)
    cleaned = cleaned.strip()
    if not cleaned:
        return ""

    tokens = re.findall(r"[A-Za-z_]+", cleaned)
    if not tokens:
        return ""

    first = tokens[0].upper()
    if first == "WITH" and len(tokens) > 1:
        return tokens[1].upper()

    return first


def _select_has_for_update(sql: str) -> bool:
    normalized = re.sub(r"/\*.*?\*/", " ", sql, flags=re.S)
    normalized = re.sub(r"--.*?$", " ", normalized, flags=re.M)
    normalized = normalized.upper()
    return "FOR UPDATE" in normalized or "FOR SHARE" in normalized


def _is_read_query(sql: str) -> bool:
    keyword = _first_statement_keyword(sql)
    if keyword not in _READ_QUERY_KEYWORDS:
        return False
    return not _select_has_for_update(sql)


def init_db_pools(minconn: Optional[int] = None, maxconn: Optional[int] = None) -> None:
    global _write_pool, _read_pool

    if _write_pool is None:
        _write_pool = create_connection_pool(
            minconn,
            maxconn,
            host=settings.db_host,
            port=settings.db_port,
        )

    if _read_pool is None:
        _read_pool = create_connection_pool(
            minconn,
            maxconn,
            host=settings.db_read_host,
            port=settings.db_read_port,
        )


def get_write_db() -> PsycopgConnection:
    if _write_pool is None:
        init_db_pools()
    assert _write_pool is not None
    return _write_pool.getconn()


def release_write_db(conn: PsycopgConnection) -> None:
    if _write_pool is None:
        conn.close()
        return
    _write_pool.putconn(conn)


def get_read_db() -> PsycopgConnection:
    if _read_pool is None:
        init_db_pools()
    assert _read_pool is not None
    return _read_pool.getconn()


def release_read_db(conn: PsycopgConnection) -> None:
    if _read_pool is None:
        conn.close()
        return
    _read_pool.putconn(conn)


def get_db_for_query(sql: str) -> PsycopgConnection:
    if _is_read_query(sql):
        target = settings.db_read_host
        role = "replica"
        logger.info("Request routed to: %s [%s]", target, role)
        return get_read_db()

    target = settings.db_host
    role = "primary"
    logger.info("Request routed to: %s [%s]", target, role)
    return get_write_db()


def release_db_for_query(conn: PsycopgConnection, sql: str) -> None:
    if _is_read_query(sql):
        release_read_db(conn)
    else:
        release_write_db(conn)


def close_db_pools() -> None:
    global _write_pool, _read_pool
    if _write_pool is not None:
        _write_pool.closeall()
        _write_pool = None
    if _read_pool is not None:
        _read_pool.closeall()
        _read_pool = None


@contextmanager
def write_db() -> Generator[PsycopgConnection, None, None]:
    conn = get_write_db()
    try:
        yield conn
    finally:
        release_write_db(conn)


@contextmanager
def read_db() -> Generator[PsycopgConnection, None, None]:
    conn = get_read_db()
    try:
        yield conn
    finally:
        release_read_db(conn)


@contextmanager
def routed_db(sql: str) -> Generator[PsycopgConnection, None, None]:
    conn = get_db_for_query(sql)
    try:
        yield conn
    finally:
        release_db_for_query(conn, sql)

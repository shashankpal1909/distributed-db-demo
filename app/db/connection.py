from contextlib import contextmanager
from typing import Generator, Optional

import psycopg2
from psycopg2 import pool
from psycopg2.extensions import connection as PsycopgConnection

from app.config.settings import settings

_connection_pool: Optional[pool.ThreadedConnectionPool] = None


def _build_dsn(
    host: str,
    port: int,
    db_name: str,
    user: str,
    password: str,
) -> str:
    return (
        f"dbname={db_name} user={user} password={password} " f"host={host} port={port}"
    )


def create_connection_pool(
    minconn: Optional[int] = None,
    maxconn: Optional[int] = None,
    host: Optional[str] = None,
    port: Optional[int] = None,
    db_name: Optional[str] = None,
    user: Optional[str] = None,
    password: Optional[str] = None,
    dsn: Optional[str] = None,
) -> pool.ThreadedConnectionPool:
    minconn = settings.db_min_conn if minconn is None else minconn
    maxconn = settings.db_max_conn if maxconn is None else maxconn
    host = settings.db_host if host is None else host
    port = settings.db_port if port is None else port
    db_name = settings.db_name if db_name is None else db_name
    user = settings.db_user if user is None else user
    password = settings.db_password if password is None else password

    if dsn is None:
        dsn = _build_dsn(host, port, db_name, user, password)

    return pool.ThreadedConnectionPool(minconn, maxconn, dsn)


def init_connection_pool(
    minconn: Optional[int] = None,
    maxconn: Optional[int] = None,
    dsn: Optional[str] = None,
) -> None:
    """Initialize the default psycopg2 threaded connection pool."""
    global _connection_pool

    if _connection_pool is not None:
        return

    _connection_pool = create_connection_pool(minconn, maxconn, dsn=dsn)


def get_connection() -> PsycopgConnection:
    """Acquire a connection from the default pool."""
    if _connection_pool is None:
        init_connection_pool()

    assert _connection_pool is not None
    return _connection_pool.getconn()


def release_connection(conn: PsycopgConnection) -> None:
    """Return a connection to the default pool."""
    if _connection_pool is None:
        conn.close()
        return

    _connection_pool.putconn(conn)


def close_connection_pool() -> None:
    """Close all connections in the default pool."""
    global _connection_pool

    if _connection_pool is not None:
        _connection_pool.closeall()
        _connection_pool = None


@contextmanager
def connection() -> Generator[PsycopgConnection, None, None]:
    """Context manager for acquiring and releasing a pooled connection."""
    conn = get_connection()
    try:
        yield conn
    finally:
        release_connection(conn)

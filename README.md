# Distributed DB Demo

A minimal FastAPI application demonstrating raw `psycopg2` Postgres connection pooling and read/write routing across a primary/replica Docker Compose setup.

## Features

- `psycopg2` connection pooling with `ThreadedConnectionPool`
- Primary/replica routing for SQL queries
- Smart router sends `SELECT ... FOR UPDATE` and write queries to the primary
- Read-only `SELECT` queries routed to the replica
- Timestamped console logging for routing decisions
- Docker Compose stack with Postgres primary and replica

## Setup

1. Create and activate the virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Ensure `.env` contains Postgres connection settings:

```text
db_host=localhost
db_port=55432
db_read_host=localhost
db_read_port=55433
db_name=mydatabase
db_user=myuser
db_password=mysecretpassword
```

4. Start the Docker Compose stack:

```bash
docker compose up -d
```

5. Run the FastAPI app:

```bash
uvicorn app.main:app --reload
```

## Routing behavior

- `INSERT`, `UPDATE`, `DELETE`, DDL → primary
- Plain `SELECT` → replica
- `SELECT ... FOR UPDATE` / `SELECT ... FOR SHARE` → primary

## Logging

The router logs requests with timestamps and role information, for example:

```text
2026-05-18 12:34:56 INFO:app.db.router:Request routed to: localhost [replica]
```

## Notes

- `app/db/router.py` contains the routing logic
- `app/config/settings.py` loads runtime DB config from `.env`
- `app/main.py` enables console logging formatting

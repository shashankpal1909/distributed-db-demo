-- create repl user for base backups
CREATE ROLE replicator
WITH
    REPLICATION LOGIN ENCRYPTED PASSWORD 'replpassword';

-- create application table in the default database (POSTGRES_DB)
CREATE TABLE IF NOT EXISTS orders (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id BIGINT,
    amount DOUBLE PRECISION,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
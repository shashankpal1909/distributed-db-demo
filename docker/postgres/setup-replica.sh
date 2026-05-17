#!/bin/bash
set -euo pipefail

# This script bootstraps a Postgres replica using pg_basebackup from the primary.
# It runs before starting the postgres server process.

PGDATA=${PGDATA:-/var/lib/postgresql/data}
PRIMARY_HOST=${PRIMARY_HOST:-primary-db}
PRIMARY_PORT=${PRIMARY_PORT:-5432}
REPL_USER=${REPLICATOR_USER:-replicator}
REPL_PASSWORD=${REPLICATOR_PASSWORD:-replpassword}

if [ -s "$PGDATA/PG_VERSION" ]; then
  echo "Postgres data directory already initialized, skipping replica bootstrap."
  exit 0
fi

# Wait for primary to be ready
until pg_isready -h "$PRIMARY_HOST" -p "$PRIMARY_PORT" -U "$POSTGRES_USER" >/dev/null 2>&1; do
  echo "Waiting for primary at $PRIMARY_HOST:$PRIMARY_PORT..."
  sleep 1
done

# Clean any accidental data (remove contents but keep mountpoint)
# Removing the mountpoint itself can fail inside container, so remove contents instead.
rm -rf "$PGDATA"/* "$PGDATA"/.[!.]* || true
mkdir -p "$PGDATA"
chown -R postgres:postgres "$PGDATA"

# Export PGPASSWORD for pg_basebackup
export PGPASSWORD="$REPL_PASSWORD"

# Run base backup as postgres user
runuser -u postgres -- pg_basebackup -h "$PRIMARY_HOST" -D "$PGDATA" -U "$REPL_USER" -v -P --wal-method=stream

# Create standby.signal (Postgres 12+)
runuser -u postgres -- touch "$PGDATA/standby.signal"

# Write primary connection info
cat >> "$PGDATA/postgresql.auto.conf" <<EOF
primary_conninfo = 'host=$PRIMARY_HOST port=$PRIMARY_PORT user=$REPL_USER password=$REPL_PASSWORD'
EOF

chown -R postgres:postgres "$PGDATA"

# Unset PGPASSWORD for safety
unset PGPASSWORD

echo "Replica bootstrap complete."

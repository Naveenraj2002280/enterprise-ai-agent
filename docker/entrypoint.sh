#!/bin/bash
set -e

echo "Starting Enterprise AI Agent..."

# Run database migrations / table creation via app startup
exec uvicorn app.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --workers "${UVICORN_WORKERS:-1}" \
    --log-level "${LOG_LEVEL:-info}"

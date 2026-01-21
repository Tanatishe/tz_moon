#!/bin/sh
set -e
python scripts/wait_db.py
alembic upgrade head
python -m app.db.seed
exec uvicorn main:app --host 0.0.0.0 --port 8000

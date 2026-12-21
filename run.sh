#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ ! -f data/reports.json ]; then .venv/bin/python dataset.py; fi
exec .venv/bin/python -m uvicorn app:app --host 127.0.0.1 --port "${PORT:-8527}"

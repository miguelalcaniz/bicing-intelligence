#!/usr/bin/env bash

set -euo pipefail

PROJECT_DIR="/home/miguel-alcaniz/Desktop/Seeking Jobs/bicing-intelligence"
UV_BIN="/home/miguel-alcaniz/.local/bin/uv"

cd "$PROJECT_DIR"

exec "$UV_BIN" run --locked python \
    scripts/fetch_current_station_status.py


    
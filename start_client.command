#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
PY_BIN="$REPO_DIR/.venv/bin/python"
if [[ ! -x "$PY_BIN" ]]; then
  PY_BIN="$(command -v python3)"
fi

PORT="${SCIDISCOVERY_CLIENT_PORT:-8788}"
echo "Starting SciDiscovery · Lean 4 Scientific Discovery Client on http://127.0.0.1:${PORT} ..."
exec "$PY_BIN" "$REPO_DIR/client/server.py" --port "$PORT" --open-browser

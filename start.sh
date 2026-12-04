#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PID_DIR="$ROOT_DIR/.pids"
LOG_DIR="$ROOT_DIR/logs"

mkdir -p "$PID_DIR" "$LOG_DIR"

# Load root .env if present
if [ -f "$ROOT_DIR/.env" ]; then
  set -a
  # shellcheck disable=SC1091
  source "$ROOT_DIR/.env"
  set +a
fi

BACKEND_PORT="${BACKEND_PORT:-8000}"
FRONTEND_PORT="${FRONTEND_PORT:-3000}"

# Configuration checks
if [ ! -d "$ROOT_DIR/backend" ] || [ ! -d "$ROOT_DIR/frontend" ]; then
  echo "Error: backend/ or frontend/ directory is missing."
  exit 1
fi

if [ ! -f "$ROOT_DIR/backend/.env" ] && [ -f "$ROOT_DIR/backend/.env.example" ]; then
  echo "Info: backend/.env not found. Creating from backend/.env.example with local SQLite fallback..."
  cp "$ROOT_DIR/backend/.env.example" "$ROOT_DIR/backend/.env"
fi

if [ ! -d "$ROOT_DIR/frontend/node_modules" ]; then
  echo "Error: frontend/node_modules not found. Run 'cd frontend && npm install' first."
  exit 1
fi

# Resolve Python executable inside backend/venv
if [ -x "$ROOT_DIR/backend/venv/Scripts/python.exe" ]; then
  PYTHON_BIN="$ROOT_DIR/backend/venv/Scripts/python.exe"
elif [ -x "$ROOT_DIR/backend/venv/bin/python" ]; then
  PYTHON_BIN="$ROOT_DIR/backend/venv/bin/python"
elif command -v python3 >/dev/null 2>&1; then
  PYTHON_BIN="python3"
elif command -v python >/dev/null 2>&1; then
  PYTHON_BIN="python"
else
  echo "Error: Python is not installed or backend/venv is missing."
  exit 1
fi

# Prevent duplicate starts
if [ -f "$PID_DIR/backend.pid" ] || [ -f "$PID_DIR/frontend.pid" ]; then
  echo "Services appear to be already running (PID files exist in .pids/). Run ./stop.sh first."
  exit 1
fi

echo "Starting Appzeon FastAPI backend on port $BACKEND_PORT..."
(
  cd "$ROOT_DIR/backend"
  exec "$PYTHON_BIN" -m uvicorn app.main:app --host 0.0.0.0 --port "$BACKEND_PORT"
) >"$LOG_DIR/backend.log" 2>&1 &
BACKEND_PID=$!
echo "$BACKEND_PID" >"$PID_DIR/backend.pid"

echo "Starting Appzeon Next.js frontend on port $FRONTEND_PORT..."
(
  cd "$ROOT_DIR/frontend"
  exec npm run dev -- -p "$FRONTEND_PORT"
) >"$LOG_DIR/frontend.log" 2>&1 &
FRONTEND_PID=$!
echo "$FRONTEND_PID" >"$PID_DIR/frontend.pid"

sleep 2

if ! kill -0 "$BACKEND_PID" 2>/dev/null; then
  echo "Error: Backend failed to start. Check $LOG_DIR/backend.log"
  "$ROOT_DIR/stop.sh" || true
  exit 1
fi

if ! kill -0 "$FRONTEND_PID" 2>/dev/null; then
  echo "Error: Frontend failed to start. Check $LOG_DIR/frontend.log"
  "$ROOT_DIR/stop.sh" || true
  exit 1
fi

echo "Appzeon is running!"
echo "  Frontend:     http://localhost:$FRONTEND_PORT"
echo "  Backend API:  http://localhost:$BACKEND_PORT"
echo "  Swagger Docs: http://localhost:$BACKEND_PORT/docs"
echo "Run ./stop.sh to stop all services."

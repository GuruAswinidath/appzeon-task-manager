#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PID_DIR="$ROOT_DIR/.pids"

stop_service() {
  local name="$1"
  local pid_file="$PID_DIR/$name.pid"

  if [ ! -f "$pid_file" ]; then
    echo "No PID file for $name; skipping."
    return 0
  fi

  local pid
  pid="$(tr -d '[:space:]' < "$pid_file")"

  if [ -z "$pid" ]; then
    rm -f "$pid_file"
    return 0
  fi

  echo "Stopping $name (PID $pid)..."

  if command -v taskkill.exe >/dev/null 2>&1; then
    taskkill.exe //PID "$pid" //T //F >/dev/null 2>&1 || true
  else
    # Stop child processes first on POSIX systems
    if command -v pkill >/dev/null 2>&1; then
      pkill -TERM -P "$pid" >/dev/null 2>&1 || true
    fi
    if kill -0 "$pid" 2>/dev/null; then
      kill -TERM "$pid" >/dev/null 2>&1 || true
      for _ in 1 2 3 4 5; do
        if ! kill -0 "$pid" 2>/dev/null; then
          break
        fi
        sleep 1
      done
      if kill -0 "$pid" 2>/dev/null; then
        kill -KILL "$pid" >/dev/null 2>&1 || true
      fi
    fi
  fi

  rm -f "$pid_file"
  echo "$name stopped."
}

stop_service "backend"
stop_service "frontend"

if [ -d "$PID_DIR" ] && [ -z "$(ls -A "$PID_DIR" 2>/dev/null)" ]; then
  rmdir "$PID_DIR" 2>/dev/null || true
fi

echo "All Appzeon services stopped."

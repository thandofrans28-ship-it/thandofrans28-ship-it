#!/usr/bin/env bash
# Linux/macOS equivalent of run.ps1:  ./run.sh [dashboard|demo|produce ...|improve N|test|status]
set -euo pipefail
cd "$(dirname "$0")"
[ -x .venv/bin/python ] || { python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt -r requirements-dev.txt; }
PY=.venv/bin/python
mode="${1:-dashboard}"; shift || true
case "$mode" in
  dashboard)
    [ -f logs/dashboard.pid ] && { echo "already running (PID $(cat logs/dashboard.pid)); ./stop.sh first"; exit 0; }
    mkdir -p logs
    nohup "$PY" -m app.cli dashboard --port "${PORT:-8765}" > logs/dashboard.out 2> logs/dashboard.err &
    sleep 2; curl -fsS "http://127.0.0.1:${PORT:-8765}/api/health" && echo && echo "dashboard: http://127.0.0.1:${PORT:-8765}" ;;
  demo) "$PY" -m app.cli demo ;;
  produce) "$PY" -m app.cli produce "$@" ;;
  improve) "$PY" -m app.cli improve --cycles "${1:-1}" ;;
  test) "$PY" -m pytest ;;
  status) "$PY" -m app.cli status ;;
  *) echo "unknown mode $mode"; exit 1 ;;
esac

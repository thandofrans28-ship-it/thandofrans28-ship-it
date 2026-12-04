#!/usr/bin/env bash
cd "$(dirname "$0")"
[ -x .venv/bin/python ] && .venv/bin/python -m app.cli stop
pkill -f "\.venv/bin/python -m app\.cli" 2>/dev/null || true
echo "AUDIOFORGE stopped."

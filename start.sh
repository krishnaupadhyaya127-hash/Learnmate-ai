#!/usr/bin/env bash
set -e

# LEARNMATE AI - One-click starter script
echo "=========================================================="
echo "  LEARNMATE AI — Multilingual, Voice-First, Visual AI"
echo "  Tagline: LEARN WITHOUT FEAR."
echo "  'Your language. Your pace. Your understanding.'"
echo "=========================================================="

export PYTHONPATH="."
export PATH="$PWD/.tools/node/bin:$PATH"

PORT=8000

# Automatically kill any existing zombie process on port 8000 to prevent [Errno 48]
OLD_PIDS=$(lsof -ti :$PORT 2>/dev/null || true)
if [ -n "$OLD_PIDS" ]; then
  echo "Freeing port $PORT (cleaning up old instances: $OLD_PIDS)..."
  kill -9 $OLD_PIDS 2>/dev/null || true
  sleep 1
fi

# Run database table initialization and health check
python3 -c "import backend.main as b; print('Backend loaded successfully. Status:', b.app.title)"

echo ""
echo "Starting LEARNMATE AI on http://localhost:$PORT ..."
echo "Visit http://localhost:$PORT in your browser to start learning!"
echo ""

python3 -m uvicorn backend.main:app --host 0.0.0.0 --port $PORT --reload

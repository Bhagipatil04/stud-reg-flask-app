#!/usr/bin/env bash
set -euo pipefail

APP_PORT="${PORT:-5000}"

python3 -m venv venv
# shellcheck disable=SC1091
source venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt

# Stop any previously running app.py from this workspace
pkill -f "[v]env/bin/python app.py" || true

# Prevent Jenkins process tree killer from terminating the background server
JENKINS_NODE_COOKIE=dontKillMe BUILD_ID=dontKillMe \
  nohup venv/bin/python app.py </dev/null >app.log 2>&1 &

for i in $(seq 1 15); do
  if curl -sf "http://127.0.0.1:${APP_PORT}/health" > /dev/null; then
    echo "Deployment succeeded. App is healthy on port ${APP_PORT}."
    exit 0
  fi
  sleep 1
done

echo "Deployment check failed after 15s. Last 30 lines of app.log:"
tail -n 30 app.log || true
exit 1

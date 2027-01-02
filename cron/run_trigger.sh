#!/bin/bash
# Run by cron every minute: look for new large earthquakes and start the steps whose waves are in.
# The steps run by themselves at low priority; each has its own file in logs/. Messages of this program
# go to logs/trigger.log. Nothing is written there when nothing starts.
cd "$(dirname "$0")/.." || exit 1
mkdir -p logs .status
LOG=logs/trigger.log
if [ "$(stat -c %s "$LOG" 2>/dev/null || echo 0)" -gt 10000000 ]; then mv "$LOG" "$LOG.old"; fi
export PYTHONUNBUFFERED=1                            # messages appear in the log at once
exec 9> .status/cron.lock
flock -n 9 || exit 0
timeout -k 10 300 env/bin/python -W ignore operations/trigger.py "$@" >> "$LOG" 2>&1 9>&-

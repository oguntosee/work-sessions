#!/usr/bin/env bash
# TEMPLATE. Starts the backend for an API test run, output to a log file.
# Usage (run in the background; stop with stop_backend.py):
#   bash start_backend.sh <log-file> [VAR=value ...]
#   e.g. bash start_backend.sh "<session>/tests/test-run/logs/backend_run1.log"
#        bash start_backend.sh "<session>/tests/test-run/logs/backend_mailfail.log" <MailHostSetting>=invalid.local
# Test-only settings go on this process as environment variables; config files are never edited.
# The defaults below are the ones every run needs (e.g. raised rate limits, so a test run is not throttled).
# Extra VAR=value arguments override them.
set -e
if [ -z "$1" ]; then echo "usage: start_backend.sh <log-file> [VAR=value ...]" >&2; exit 2; fi
LOG_FILE="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"   # absolute, before the cd below
shift
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# ── Project settings: fill these in ──
BACKEND_DIR="$HERE/../<backend-repo>/<api-project>"   # folder the start command runs in
START_CMD=("<start command>")                          # e.g. (npm run dev), (python -m uvicorn app:app --port <port>), (dotnet run)
# export RateLimiting__Default__PermitLimit=5000       # default test-only settings (example; the names depend on the project)
# ──

cd "$BACKEND_DIR"
for kv in "$@"; do export "$kv"; done
exec "${START_CMD[@]}" > "$LOG_FILE" 2>&1

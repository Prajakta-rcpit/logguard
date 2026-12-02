#!/usr/bin/env bash
# Run LogGuard against a supplied log file.
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <log-file>"
  exit 2
fi

LOG_FILE="$1"
if [[ ! -f "$LOG_FILE" ]]; then
  echo "Error: file not found: $LOG_FILE" >&2
  exit 1
fi

mkdir -p reports
TIMESTAMP="$(date +%Y%m%d_%H%M%S)"
OUTPUT="reports/report_${TIMESTAMP}.json"

python logguard.py --file "$LOG_FILE" --output "$OUTPUT"
echo "Analysis complete."

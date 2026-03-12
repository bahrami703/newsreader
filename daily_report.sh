#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

START=$(TZ=UTC date -d "24 hours ago" +"%Y-%m-%dT%H:%M:%SZ" 2>/dev/null || \
        TZ=UTC date -v-1d +"%Y-%m-%dT%H:%M:%SZ")
END=$(TZ=UTC date +"%Y-%m-%dT%H:%M:%SZ")
OUT="report_$(TZ=UTC date +%Y-%m-%d_%H%M)"

[ -f .env ] && source .env

mkdir -p output

echo "Generating daily report: $START to $END"

if python3 main.py --start-date "$START" --end-date "$END" --mode text --out "$OUT"; then
    REPORT_PATH="output/${OUT}.pdf"
    if [ -f "$REPORT_PATH" ]; then
        echo "Report generated: $REPORT_PATH"
        ls -lh "$REPORT_PATH"
        exit 0
    else
        echo "Error: PDF not found at $REPORT_PATH" >&2
        exit 1
    fi
else
    echo "Error: Crawler failed" >&2
    exit 1
fi

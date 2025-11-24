#!/bin/bash

# One-liner log generator for testing
# Usage: ./generate_logs.sh [file] [interval]

FILE=${1:-test.log}
INTERVAL=${2:-1}

echo "📝 Generating logs to $FILE every ${INTERVAL}s (Ctrl+C to stop)"

# Create initial entries if file doesn't exist
if [ ! -f "$FILE" ]; then
    for i in {1..10}; do
        echo "Initial log line $i - $(date)" >> "$FILE"
    done
    echo "✓ Created $FILE with 10 initial lines"
fi

# Continuous generation
COUNT=1
while true; do
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Log entry #$COUNT" | tee -a "$FILE"
    COUNT=$((COUNT + 1))
    sleep "$INTERVAL"
done

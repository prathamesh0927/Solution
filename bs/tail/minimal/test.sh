#!/bin/bash

# Simple test script for interview demo

echo "Creating test log file..."
echo "Initial log line 1" > test.log
echo "Initial log line 2" >> test.log
echo "Initial log line 3" >> test.log

echo "Starting server in background..."
python3 server_minimal.py &
SERVER_PID=$!

echo "Waiting for server to start..."
sleep 2

echo "Server running at http://localhost:8000"
echo "Open browser to see real-time logs"
echo ""
echo "Generating new log entries every 2 seconds..."
echo "Press Ctrl+C to stop"

trap "kill $SERVER_PID 2>/dev/null; exit" INT

COUNT=4
while true; do
    echo "Log entry $COUNT - $(date '+%H:%M:%S')" >> test.log
    echo "✓ Added: Log entry $COUNT"
    COUNT=$((COUNT + 1))
    sleep 2
done

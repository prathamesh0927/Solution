#!/bin/bash

# Start the log watcher server and optionally the log generator

echo "🚀 Starting Log Watcher Server..."
echo "================================"

# Function to cleanup on exit
cleanup() {
    echo -e "\n🛑 Shutting down..."
    kill $SERVER_PID 2>/dev/null
    kill $GENERATOR_PID 2>/dev/null
    exit 0
}

# Set up trap for cleanup
trap cleanup INT TERM

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    exit 1
fi

# Check if dependencies are installed
echo "📦 Checking dependencies..."
python3 -c "import fastapi, uvicorn" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "📥 Installing dependencies..."
    pip install -r requirements.txt
fi

# Ask user if they want to generate test logs
read -p "Do you want to generate test logs? (y/n): " -n 1 -r
echo

# Start the server
echo -e "\n🌐 Starting FastAPI server..."
LOG_FILE_PATH=${LOG_FILE_PATH:-"test.log"} python3 server.py &
SERVER_PID=$!

# Give server time to start
sleep 2

# Open browser
echo -e "\n🌍 Opening browser..."
if [[ "$OSTYPE" == "darwin"* ]]; then
    open http://localhost:8000
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    xdg-open http://localhost:8000 2>/dev/null || echo "Please open http://localhost:8000 in your browser"
else
    echo "Please open http://localhost:8000 in your browser"
fi

# Start log generator if requested
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "\n📝 Starting log generator..."
    python3 log_generator.py --mode continuous --interval 1 &
    GENERATOR_PID=$!
    echo "Log generator started (PID: $GENERATOR_PID)"
fi

echo -e "\n✅ System is running!"
echo "================================"
echo "Server URL: http://localhost:8000"
echo "Log file: ${LOG_FILE_PATH:-test.log}"
echo -e "\nPress Ctrl+C to stop all services"
echo "================================"

# Wait for processes
wait

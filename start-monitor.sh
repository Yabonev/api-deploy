#!/bin/bash

echo "🚀 Starting API Monitor Dashboard..."
echo ""

# Check if monitor is already running
if lsof -Pi :7500 -sTCP:LISTEN -t >/dev/null ; then
    echo "⚠️  Monitor already running on port 7500"
    echo "🌐 Opening browser..."
    
    # Open browser
    if command -v open &> /dev/null; then
        # macOS
        open http://localhost:7500
    elif command -v xdg-open &> /dev/null; then
        # Linux
        xdg-open http://localhost:7500
    fi
    
    exit 0
fi

# Install dependencies with uv
echo "📦 Installing dependencies..."
uv sync

echo ""
echo "🎯 Starting monitor server..."
echo "📊 Dashboard will be available at: http://localhost:7500"

# Start the monitor server in background
uv run python monitor-server.py &

# Wait for server to start
sleep 2

# Open browser
echo "🌐 Opening browser..."
if command -v open &> /dev/null; then
    # macOS
    open http://localhost:7500
elif command -v xdg-open &> /dev/null; then
    # Linux
    xdg-open http://localhost:7500
fi

echo ""
echo "✅ Monitor is running at http://localhost:7500"
echo "Press Ctrl+C to stop the monitor"

# Wait for the background process
wait
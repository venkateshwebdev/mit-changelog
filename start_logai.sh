#!/bin/bash

echo "🚀 Starting LogAI Changelog Analysis System"
echo "==========================================="
echo ""

# Check if we're in the right directory
if [ ! -f "gui/api/endpoints.py" ]; then
    echo "❌ Error: Please run this script from the logai root directory"
    exit 1
fi

# Activate virtual environment
echo "🐍 Activating virtual environment..."
source /Users/venkatesh/.venv/ai_experimentation/bin/activate
if [ $? -eq 0 ]; then
    echo "✅ Virtual environment activated"
else
    echo "❌ Failed to activate virtual environment"
    exit 1
fi

# Start API server in background
echo "📡 Starting API Server on port 5000..."
python3 gui/api/endpoints.py &
API_PID=$!
echo "✅ API Server started (PID: $API_PID)"
echo ""

# Wait a moment for API to start
sleep 2

# Start React frontend
echo "⚛️  Starting React Frontend on port 3000..."
cd frontend
npm start &
REACT_PID=$!
echo "✅ React Frontend started (PID: $REACT_PID)"
echo ""

echo "🎉 System is running!"
echo "==========================================="
echo "📡 API Server: http://localhost:5000/api"
echo "⚛️  React App: http://localhost:3001"
echo ""
echo "Press Ctrl+C to stop both servers"
echo ""

# Wait for Ctrl+C
trap "echo ''; echo '🛑 Stopping servers...'; kill $API_PID $REACT_PID 2>/dev/null; echo '✅ Servers stopped'; exit" INT

# Keep script running
wait

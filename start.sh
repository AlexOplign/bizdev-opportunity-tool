#!/bin/bash

# TroMill BizDev Startup Script
# Runs both backend and frontend in separate terminal windows

echo "🚀 Starting TroMill BizDev..."

# Check if .env exists
if [ ! -f "backend/.env" ]; then
    echo "⚠️  No .env file found. Copying template..."
    cp backend/.env.template backend/.env
    echo "📝 Please edit backend/.env and add your ANTHROPIC_API_KEY"
    echo "Then run this script again."
    exit 1
fi

# Check for ANTHROPIC_API_KEY
if ! grep -q "ANTHROPIC_API_KEY=sk-" backend/.env; then
    echo "⚠️  ANTHROPIC_API_KEY not configured in backend/.env"
    echo "Please add your API key and try again."
    exit 1
fi

# Start backend
echo "🔧 Starting backend..."
cd backend
source venv/bin/activate 2>/dev/null || {
    echo "Creating Python virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
}

# Run backend in background
python main.py &
BACKEND_PID=$!
echo "✅ Backend running (PID: $BACKEND_PID) at http://localhost:8000"

cd ..

# Start frontend
echo "🎨 Starting frontend..."
cd frontend

if [ ! -d "node_modules" ]; then
    echo "Installing npm packages..."
    npm install
fi

npm run dev &
FRONTEND_PID=$!
echo "✅ Frontend running (PID: $FRONTEND_PID) at http://localhost:5173"

cd ..

echo ""
echo "================================================"
echo "✨ TroMill BizDev is running!"
echo "================================================"
echo "Frontend: http://localhost:5173"
echo "Backend:  http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop both services"
echo "================================================"

# Wait for Ctrl+C
trap "kill $BACKEND_PID $FRONTEND_PID; echo ''; echo '👋 Shutting down...'; exit" INT

# Keep script running
wait

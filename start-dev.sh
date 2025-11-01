#!/bin/bash

echo "🚀 Starting CuraLink Development Environment..."

# Start Backend
echo "📦 Starting FastAPI Backend..."
cd curalink-backend
python -m pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# Start Frontend
echo "🎨 Starting Next.js Frontend..."
cd ../curalink-frontend
npm install
npm run dev &
FRONTEND_PID=$!

echo "✅ Development servers started!"
echo "🔗 Frontend: http://localhost:3000"
echo "🔗 Backend API: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all servers"

# Wait for interrupt signal
trap "kill $BACKEND_PID $FRONTEND_PID; exit" INT
wait

@echo off
echo 🚀 Starting CuraLink Development Environment...

echo 📦 Installing Backend Dependencies...
cd curalink-backend
python -m pip install -r requirements.txt

echo 🔗 Starting FastAPI Backend...
start "FastAPI Backend" cmd /k "uvicorn main:app --reload --host 0.0.0.0 --port 8000"

echo 🎨 Installing Frontend Dependencies...
cd ..\curalink-frontend
call npm install

echo 🔗 Starting Next.js Frontend...
start "Next.js Frontend" cmd /k "npm run dev"

echo.
echo ✅ Development servers started!
echo 🔗 Frontend: http://localhost:3000
echo 🔗 Backend API: http://localhost:8000
echo 📚 API Docs: http://localhost:8000/docs
echo.
echo Press any key to exit this window...
pause >nul

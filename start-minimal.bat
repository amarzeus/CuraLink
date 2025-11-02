@echo off
echo 🚀 Starting CuraLink (Minimal Mode)...

echo 📦 Checking Python environment...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found! Please install Python 3.9+ first.
    pause
    exit /b 1
)

echo 📦 Setting up Backend...
cd curalink-backend
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

call venv\Scripts\activate

echo Installing basic requirements...
pip install -r requirements-basic.txt

echo 🔗 Starting FastAPI Backend (Basic Mode)...
start "FastAPI Backend" cmd /k "call venv\Scripts\activate && python main.py"

echo 🎨 Setting up Frontend...
cd ..\curalink-frontend

echo Installing npm packages...
call npm install

echo 🔗 Starting Next.js Frontend...
start "Next.js Frontend" cmd /k "npm run dev"

echo.
echo ✅ Development servers started in minimal mode!
echo 🔗 Frontend: http://localhost:3000
echo 🔗 Backend API: http://localhost:8000
echo 📚 API Docs: http://localhost:8000/docs
echo.
echo 💡 Note: Running in basic mode without AI features
echo    To enable AI features, use: pip install -r requirements.txt
echo.
echo Press any key to exit this window...
pause >nul

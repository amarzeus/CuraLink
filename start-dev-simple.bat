@echo off
echo 🚀 Starting CuraLink Development Environment...

echo 📦 Checking Python environment...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found! Please install Python 3.9+ first.
    pause
    exit /b 1
)

echo 📦 Checking Node.js environment...
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js not found! Please install Node.js 18+ first.
    pause
    exit /b 1
)

echo 📦 Installing Backend Dependencies...
cd curalink-backend
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

call venv\Scripts\activate

echo Installing requirements...
python -m pip install -r requirements.txt

echo 🔗 Starting FastAPI Backend...
start "FastAPI Backend" cmd /k "call venv\Scripts\activate && python main.py"

echo 🎨 Installing Frontend Dependencies...
cd ..\curalink-frontend

echo Installing npm packages...
call npm install

echo 🔗 Starting Next.js Frontend...
start "Next.js Frontend" cmd /k "npm run dev"

echo.
echo ✅ Development servers started!
echo 🔗 Frontend: http://localhost:3000
echo 🔗 Backend API: http://localhost:8000
echo 📚 API Docs: http://localhost:8000/docs
echo.
echo ⏳ Waiting for servers to start...
timeout /t 10 /nobreak >nul

echo 🧪 Testing API connection...
curl -s http://localhost:8000/health >nul 2>&1
if errorlevel 1 (
    echo ⚠️ Backend not responding yet, please wait a moment...
) else (
    echo ✅ Backend is responding!
)

echo.
echo Press any key to exit this window...
pause >nul

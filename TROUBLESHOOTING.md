# CuraLink Troubleshooting Guide

## 🚨 Common Issues and Solutions

### 1. Backend Won't Start

#### Problem: Python/Import Errors
**Error**: `ModuleNotFoundError: No module named 'app'`

**Solution**:
```bash
# Make sure you're in the correct directory
cd curalink-backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements-basic.txt  # For basic mode
# OR
pip install -r requirements.txt      # For full AI features
```

#### Problem: Database Connection Error
**Error**: `could not connect to server: Connection refused`

**Solution**:
1. Make sure PostgreSQL is installed and running
2. Create the database:
   ```bash
   createdb curalink
   ```
3. Check your `.env` file:
   ```env
   DATABASE_URL=postgresql://postgres:password@localhost:5432/curalink
   ```

#### Problem: Port Already in Use
**Error**: `Address already in use`

**Solution**:
```bash
# Find process using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID with actual process ID)
taskkill /PID <PID> /F

# OR use different port
uvicorn main:app --reload --port 8001
```

### 2. Frontend Won't Start

#### Problem: Node.js Not Found
**Error**: `'node' is not recognized`

**Solution**:
1. Install Node.js 18+ from [nodejs.org](https://nodejs.org/)
2. Restart your terminal/command prompt
3. Verify installation:
   ```bash
   node --version
   npm --version
   ```

#### Problem: npm Install Fails
**Error**: `npm ERR! code ERESOLVE`

**Solution**:
```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and package-lock.json
rmdir /s node_modules
del package-lock.json

# Reinstall
npm install
```

#### Problem: Port 3000 Already in Use
**Solution**:
```bash
# Kill process on port 3000
netstat -ano | findstr :3000
taskkill /PID <PID> /F

# OR use different port
npm run dev -- -p 3001
```

### 3. AI Services Not Working

#### Problem: AI Import Errors
**Error**: `ImportError: No module named 'openai'`

**Solution**:
```bash
# Install AI dependencies
pip install -r requirements.txt

# OR install specific packages
pip install openai anthropic google-generativeai sentence-transformers pinecone-client weaviate-client
```

#### Problem: API Key Errors
**Error**: `AuthenticationError: Incorrect API key`

**Solution**:
1. Copy `.env.example` to `.env`
2. Add your API keys:
   ```env
   OPENAI_API_KEY=sk-your-key-here
   ANTHROPIC_API_KEY=your-key-here
   GEMINI_API_KEY=your-key-here
   ```
3. Restart the backend

### 4. Database Issues

#### Problem: Migration Errors
**Error**: `Target database is not up to date`

**Solution**:
```bash
# Run migrations
alembic upgrade head

# If stuck, reset and re-run
alembic downgrade base
alembic upgrade head
```

#### Problem: Permission Denied
**Error**: `FATAL: database "curalink" does not exist`

**Solution**:
```bash
# Connect to PostgreSQL
psql postgres

# Create database
CREATE DATABASE curalink;

# Create user (optional)
CREATE USER curalink_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE curalink TO curalink_user;
```

### 5. Redis Issues

#### Problem: Redis Connection Failed
**Error**: `Redis connection failed`

**Solution**:
1. Install and start Redis:
   ```bash
   # Windows (using WSL)
   sudo service redis-server start
   
   # macOS
   brew services start redis
   
   # Docker
   docker run -d -p 6379:6379 redis:latest
   ```

2. Update `.env`:
   ```env
   REDIS_URL=redis://localhost:6379
   ```

### 6. Performance Issues

#### Problem: Slow Startup
**Solution**:
1. Use minimal requirements first:
   ```bash
   pip install -r requirements-basic.txt
   ```
2. Install AI features later:
   ```bash
   pip install -r requirements.txt
   ```

#### Problem: High Memory Usage
**Solution**:
1. Disable AI services in `.env`:
   ```env
   ENABLE_AI_SERVICES=false
   ```
2. Use lighter models:
   ```env
   AI_MODEL=gpt-3.5-turbo
   ```

## 🔧 Quick Fixes

### Reset Everything
```bash
# Backend reset
cd curalink-backend
rmdir /s venv
python -m venv venv
venv\Scripts\activate
pip install -r requirements-basic.txt
python main.py

# Frontend reset
cd ../curalink-frontend
rmdir /s node_modules
del package-lock.json
npm install
npm run dev
```

### Check Dependencies
```bash
# Python
pip list

# Node.js
npm list --depth=0
```

### Test Basic Setup
```bash
# Test backend
curl http://localhost:8000/health

# Test frontend
curl http://localhost:3000
```

## 📞 Getting Help

### Check Logs
- **Backend logs**: Look at the terminal where you started the backend
- **Frontend logs**: Look at the terminal where you started npm run dev
- **Browser console**: Press F12, go to Console tab

### Common Debug Commands
```bash
# Check Python environment
python --version
pip --version

# Check Node.js environment
node --version
npm --version

# Check database connection
psql postgresql://postgres:password@localhost:5432/curalink

# Check Redis connection
redis-cli ping
```

### Create Minimal Test
```python
# test_basic.py
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Basic test working"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

Run with: `python test_basic.py`

## 🚀 Startup Scripts

### Use the Right Script
- **`start-minimal.bat`**: Basic mode, fastest startup
- **`start-dev-simple.bat`**: Full setup with error checking
- **`start-dev.bat`**: Original script (may have issues)

### Manual Startup
```bash
# Terminal 1 - Backend
cd curalink-backend
venv\Scripts\activate
python main.py

# Terminal 2 - Frontend
cd curalink-frontend
npm run dev
```

## 📋 Environment Checklist

Before starting, make sure you have:
- [ ] Python 3.9+ installed
- [ ] Node.js 18+ installed
- [ ] PostgreSQL running
- [ ] Redis running (optional for basic mode)
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] Environment variables set
- [ ] Database created
- [ ] Migrations run

If you're still having issues, please:
1. Check the error messages carefully
2. Try the minimal setup first
3. Gradually add features
4. Check the logs for specific errors
5. Ask for help with specific error messages

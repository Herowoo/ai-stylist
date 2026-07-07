@echo off
setlocal enabledelayedexpansion

REM AI Stylist - 一键启动开发环境 (Windows Cmd)
REM 用法: start.bat

echo ========================================
echo   AI Stylist - Dev Environment Start
echo ========================================

set "ROOT_DIR=%~dp0"
set "BACKEND_DIR=%ROOT_DIR%backend"
set "FRONTEND_DIR=%ROOT_DIR%frontend"
set "VENV_DIR=%ROOT_DIR%.venv"
if "%BACKEND_PORT%"=="" set "BACKEND_PORT=8001"
if "%FRONTEND_PORT%"=="" set "FRONTEND_PORT=3000"

echo.
echo [0/5] Checking environment...

python --version >nul 2>&1
if errorlevel 1 (
  echo   FAIL: Python not found. Please install Python 3.11+
  pause
  exit /b 1
)
echo   OK: Python found

node --version >nul 2>&1
if errorlevel 1 (
  echo   FAIL: Node.js not found. Please install Node.js 18+
  pause
  exit /b 1
)
echo   OK: Node.js found

echo.
echo [1/5] Python virtual environment...
if not exist "%VENV_DIR%\Scripts\python.exe" (
  python -m venv "%VENV_DIR%"
  echo   OK: venv created
) else (
  echo   OK: venv exists
)

echo.
echo [2/5] Installing backend dependencies...
call "%VENV_DIR%\Scripts\activate.bat"
pip install -r "%BACKEND_DIR%\requirements.txt" -q
if errorlevel 1 (
  echo   FAIL: pip install failed
  pause
  exit /b 1
)
echo   OK: backend deps installed

echo.
echo [3/5] Initializing database...
cd /d "%BACKEND_DIR%"
if exist ai_stylist.db (
  echo   OK: database exists
) else (
  python seed_data.py
  echo   OK: seed data inserted
)

echo.
echo [4/5] Installing frontend dependencies...
cd /d "%FRONTEND_DIR%"
if not exist node_modules (
  npm install --silent
  echo   OK: frontend deps installed
) else (
  echo   OK: frontend deps exist
)

echo.
echo [5/5] Starting services...
echo.

REM Start backend
cd /d "%BACKEND_DIR%"
start "ai-stylist-backend" /B python -m uvicorn app.main:app --host 0.0.0.0 --port %BACKEND_PORT%
echo   OK: Backend at http://localhost:%BACKEND_PORT%

REM Start frontend
cd /d "%FRONTEND_DIR%"
start "ai-stylist-frontend" /B npm run dev
echo   OK: Frontend at http://localhost:%FRONTEND_PORT%

cd /d "%ROOT_DIR%"

timeout /t 5 /nobreak >nul

echo.
echo ========================================
echo   Services started!
echo.
echo   Frontend: http://localhost:%FRONTEND_PORT%
echo   Backend:  http://localhost:%BACKEND_PORT%
echo   API Docs: http://localhost:%BACKEND_PORT%/docs
echo.
echo   Test: curl http://localhost:%BACKEND_PORT%/health
echo ========================================
echo.
echo   Press any key to check process status...
pause >nul

tasklist /FI "IMAGENAME eq python.exe" /NH 2>nul | findstr /i python
tasklist /FI "IMAGENAME eq node.exe" /NH 2>nul | findstr /i node

echo.
echo   To stop: taskkill /F /IM python.exe
echo   To stop: taskkill /F /IM node.exe
pause

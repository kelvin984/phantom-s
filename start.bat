@echo off
REM PhantomGuard AI - Quick Start Script (Windows)
REM Usage: start.bat

setlocal enabledelayedexpansion

echo.
echo ============================================================
echo.                   [PHANTOMGUARD AI - QUICK START]
echo.
echo ============================================================
echo.

REM Check Python installation
echo [1/6] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo X Python not found. Please install Python 3.8+
    exit /b 1
)
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [OK] Python %PYTHON_VERSION% found
echo.

REM Create virtual environment
echo [2/6] Setting up virtual environment...
if not exist "venv" (
    python -m venv venv
    echo [OK] Virtual environment created
) else (
    echo [OK] Virtual environment already exists
)
call venv\Scripts\activate.bat
echo.

REM Install dependencies
echo [3/6] Installing dependencies...
pip install -q -r requirements.txt
echo [OK] Dependencies installed
echo.

REM Create directories
echo [4/6] Creating storage directories...
if not exist "storage\encrypted_files" mkdir storage\encrypted_files
if not exist "storage\logs" mkdir storage\logs
if not exist "storage\sessions" mkdir storage\sessions
if not exist "database" mkdir database
echo [OK] Directory structure created
echo.

REM Initialize database
echo [5/6] Initializing database...
python -c "from database.db_manager import DatabaseManager; db = DatabaseManager()" 2>nul
echo [OK] Database initialized
echo.

REM Start backend
echo [6/6] Starting backend server...
echo.
echo ============================================================
echo.                [BACKEND RUNNING ON PORT 5000]
echo.
echo   Open frontend in browser:
echo   file:///%CD%\frontend\index.html
echo.
echo   Or run in new terminal:
echo   cd frontend ^&^& python -m http.server 8000
echo.
echo   Test Account:
echo   Email: test@phantom.io
echo   Password: Test@123456!
echo.
echo   Press Ctrl+C to stop server
echo.
echo ============================================================
echo.

cd backend
python app.py
pause

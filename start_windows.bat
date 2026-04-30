@echo off
REM ORP Calculator - Windows Startup Script
REM Double-click this file to launch the app

cd /d "%~dp0"

echo =========================================
echo   ORP Calculator - Starting Up...
echo =========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo X Python is not installed.
    echo   Please install it from https://www.python.org/downloads/
    echo   Make sure to check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Setting up virtual environment (first time only^)...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt --quiet

echo.
echo Starting ORP Calculator...
echo Opening in your browser at http://localhost:8501
echo Press Ctrl+C to stop the app.
echo.

REM Launch the app
streamlit run app.py --server.port 8501

pause

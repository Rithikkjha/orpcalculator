@echo off
REM =========================================
REM   Build ORP Calculator .exe for Windows
REM =========================================
REM Run this on a Windows machine to create the .exe
REM Requires Python 3.9+ installed

cd /d "%~dp0"

echo =========================================
echo   Building ORP Calculator .exe
echo =========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo X Python is not installed.
    echo   Install from https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Install build dependencies
echo Installing dependencies...
pip install pandas openpyxl pyinstaller --quiet

echo.
echo Building .exe (this may take 1-2 minutes)...
echo.

pyinstaller --onefile --windowed --name "ORP Calculator" --icon=NONE orp_desktop.py

echo.
echo =========================================
echo   Build Complete!
echo =========================================
echo.
echo The .exe is at: dist\ORP Calculator.exe
echo.
echo To distribute, copy these files together:
echo   - dist\ORP Calculator.exe
echo   - orp_logic.xlsx
echo   - insurance_logic.csv
echo   - accessories.csv
echo.
echo All 4 files must be in the SAME folder.
echo =========================================
echo.

REM Copy data files next to the exe
if not exist "dist" mkdir dist
copy /Y orp_logic.xlsx dist\ >nul 2>&1
copy /Y insurance_logic.csv dist\ >nul 2>&1
copy /Y accessories.csv dist\ >nul 2>&1

echo Data files copied to dist\ folder.
echo The dist\ folder is ready to share!
echo.
pause

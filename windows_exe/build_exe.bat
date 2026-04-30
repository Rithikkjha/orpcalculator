@echo off
REM =========================================
REM   Build ORP Calculator .exe for Windows
REM =========================================

cd /d "%~dp0"

echo =========================================
echo   Building ORP Calculator .exe
echo =========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo Python not found. Attempting to install...
    echo.
    echo Downloading Python installer...
    powershell -Command "Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.12.4/python-3.12.4-amd64.exe' -OutFile 'python_installer.exe'"
    echo Installing Python (this may take a minute^)...
    python_installer.exe /quiet InstallAllUsers=1 PrependPath=1 Include_test=0
    del python_installer.exe
    echo.
    echo Please CLOSE and REOPEN this window, then run build_exe.bat again.
    pause
    exit /b 0
)

echo Python found: 
python --version
echo.

REM Install build dependencies
echo Installing dependencies...
pip install pandas openpyxl pyinstaller --quiet

echo.
echo Building .exe (this may take 1-2 minutes)...
echo.

pyinstaller --onefile --windowed --name "ORP Calculator" --icon=NONE orp_desktop.py

echo.

REM Copy data files next to the exe
if not exist "dist" mkdir dist
copy /Y orp_logic.xlsx dist\ >nul 2>&1
copy /Y insurance_logic.csv dist\ >nul 2>&1
copy /Y accessories.csv dist\ >nul 2>&1

echo =========================================
echo   Build Complete!
echo =========================================
echo.
echo Ready to share: the dist\ folder contains:
echo   - ORP Calculator.exe
echo   - orp_logic.xlsx
echo   - insurance_logic.csv
echo   - accessories.csv
echo.
echo Zip the dist\ folder and share it!
echo =========================================
echo.
pause

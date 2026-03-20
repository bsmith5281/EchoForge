@echo off
REM EchoForge Setup & Build Script for Windows
REM This script sets up the project and builds an executable

echo ==================================================
echo EchoForge Setup & Build
echo ==================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.11+
    pause
    exit /b 1
)

echo [1/4] Installing dependencies...
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo [2/4] Installing PyInstaller...
python -m pip install --upgrade pyinstaller
if errorlevel 1 (
    echo ERROR: Failed to install PyInstaller
    pause
    exit /b 1
)

echo.
echo [3/4] Building executable...
echo NOTE: Running as non-admin (closes this window if prompted)
python -m PyInstaller build.spec
if errorlevel 1 (
    echo ERROR: PyInstaller build failed
    echo Check docs/BUILD_GUIDE.md for troubleshooting
    pause
    exit /b 1
)

echo.
echo ==================================================
echo BUILD SUCCESSFUL!
echo ==================================================
echo.
echo Your executable is ready at: dist\EchoForge-API.exe
echo.
echo To test:
    echo 1. Double-click dist\EchoForge-API.exe
    echo 2. Open http://localhost:5000 in your browser
    echo.
    echo To deploy to itch.io:
    echo 1. Follow instructions in docs/BUILD_GUIDE.md
    echo.
    pause
    exit /b 0

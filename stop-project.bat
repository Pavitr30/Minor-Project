@echo off
echo ========================================
echo   Stopping Steganography Project
echo ========================================
echo.

REM Navigate to project directory
cd /d "%~dp0"

echo Stopping containers...
docker-compose down

if errorlevel 1 (
    echo.
    echo [WARNING] Some containers may not have stopped properly.
    echo This is usually okay if containers weren't running.
)

echo.
echo ========================================
echo   Project Stopped
echo ========================================
echo.
echo Containers have been stopped and removed.
echo.
echo Note: Docker Desktop is still running.
echo To stop Docker Desktop:
echo 1. Right-click Docker icon in system tray
echo 2. Click "Quit Docker Desktop"
echo.
pause


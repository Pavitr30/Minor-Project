@echo off
echo ========================================
echo   Starting Steganography Project
echo ========================================
echo.

REM Check if Docker is running
docker --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not running!
    echo.
    echo Please start Docker Desktop first:
    echo 1. Click Windows Start button
    echo 2. Search for "Docker Desktop"
    echo 3. Click to start it
    echo 4. Wait for Docker to be ready (30-60 seconds)
    echo 5. Run this script again
    echo.
    pause
    exit /b 1
)

echo [OK] Docker is running
echo.

REM Navigate to project directory (adjust path if needed)
cd /d "%~dp0"

echo Starting containers...
docker-compose up -d

if errorlevel 1 (
    echo.
    echo [ERROR] Failed to start containers!
    echo Check the error messages above.
    pause
    exit /b 1
)

echo.
echo [SUCCESS] Project started successfully!
echo.
echo Waiting for containers to be ready...
timeout /t 5 /nobreak >nul

echo.
echo ========================================
echo   Project Status
echo ========================================
docker-compose ps

echo.
echo ========================================
echo   Access Your Application
echo ========================================
echo Frontend: http://localhost:3000
echo Backend:  http://localhost:5000
echo.
echo To view logs: docker-compose logs -f
echo To stop:      Run stop-project.bat
echo.
pause


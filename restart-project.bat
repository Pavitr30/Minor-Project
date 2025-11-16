@echo off
echo ========================================
echo   Restarting Steganography Project
echo ========================================
echo.

REM Navigate to project directory
cd /d "%~dp0"

echo Stopping existing containers...
docker-compose down

echo.
echo Starting containers with latest changes...
docker-compose up --build -d

if errorlevel 1 (
    echo.
    echo [ERROR] Failed to restart containers!
    echo Check the error messages above.
    pause
    exit /b 1
)

echo.
echo [SUCCESS] Project restarted successfully!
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
pause


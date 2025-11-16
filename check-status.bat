@echo off
echo ========================================
echo   Project Status Check
echo ========================================
echo.

REM Check if Docker is running
docker --version >nul 2>&1
if errorlevel 1 (
    echo [STATUS] Docker Desktop: NOT RUNNING
    echo.
    echo Please start Docker Desktop first.
    pause
    exit /b 1
) else (
    echo [STATUS] Docker Desktop: RUNNING
)

echo.
REM Navigate to project directory
cd /d "%~dp0"

echo ========================================
echo   Container Status
echo ========================================
docker-compose ps

echo.
echo ========================================
echo   Quick Commands
echo ========================================
echo View logs:        docker-compose logs -f
echo Stop project:     stop-project.bat
echo Restart project:  restart-project.bat
echo.
pause


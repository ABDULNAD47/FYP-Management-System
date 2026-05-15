@echo off
echo ============================================
echo   FYP Management System - Test Runner
echo ============================================
echo.

:: Check if server is running
echo Checking server...
curl -s http://localhost:3000/login >nul 2>&1
if %errorlevel% neq 0 (
    echo [!] Server is NOT running. Starting it now...
    start "FYP Server" /D "%~dp0fyp-app" cmd /c "node server.js && pause"
    timeout /t 3 /nobreak >nul
) else (
    echo [OK] Server is running on http://localhost:3000
)

echo.
echo Running tests...
echo.

set PYTHON=C:\Users\Abdullah\AppData\Local\Python\pythoncore-3.14-64\python.exe

if "%1"=="" (
    "%PYTHON%" -m pytest -v
) else (
    "%PYTHON%" -m pytest %1 -v
)

echo.
echo Done!
pause

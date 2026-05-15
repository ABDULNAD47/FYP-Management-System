@echo off
echo Starting FYP Management System server...
echo Server will be available at http://localhost:3000
echo Press Ctrl+C to stop.
echo.
cd /D "%~dp0fyp-app"
node server.js
pause

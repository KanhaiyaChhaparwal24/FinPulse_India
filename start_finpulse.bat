@echo off
echo.
echo ======================================
echo   FinPulse India - Startup Script
echo ======================================
echo.

echo Starting Backend Server...
start "FinPulse Backend" cmd /k "python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload"

timeout /t 3 /nobreak > nul

echo Starting Frontend Server...
start "FinPulse Frontend" cmd /k "cd frontend && python server.py"

echo.
echo ======================================
echo   FinPulse India Started Successfully!
echo ======================================
echo Backend API: http://localhost:8000
echo Backend Docs: http://localhost:8000/docs
echo Frontend: http://localhost:3000
echo.
echo Press any key to exit...
pause > nul

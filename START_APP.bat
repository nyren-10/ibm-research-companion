@echo off
echo ============================================================
echo      Starting IBM Research Companion (Problem Statement #7)
echo ============================================================
echo.
echo Freeing port 8000 if occupied by previous session...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":8000 "') do (
    taskkill /F /PID %%a >nul 2>&1
)

echo.
echo Launching unified full-stack server on http://localhost:8000...
echo Serving React 19 Frontend + FastAPI Backend + Academic Harvesters
echo.

start "" "http://localhost:8000"
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
pause

@echo off
REM 启动后端开发服务器
cd /d "%~dp0..\backend"

if not exist ".venv\Scripts\activate.bat" (
    echo [ERROR] .venv not found. Run: python -m venv .venv
    pause
    exit /b 1
)

call .venv\Scripts\activate.bat
echo Starting YiLian CET backend at http://127.0.0.1:8000 ...
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
pause

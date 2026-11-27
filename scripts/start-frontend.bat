@echo off
REM 启动前端开发服务器
cd /d "%~dp0..\frontend"

if not exist "node_modules" (
    echo [ERROR] node_modules not found. Run: npm install
    pause
    exit /b 1
)

echo Starting YiLian CET frontend at http://127.0.0.1:5173 ...
npm run dev
pause

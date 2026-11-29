@echo off
chcp 65001 >nul
REM ============================================================
REM 译练 CET - 一键备份数据库（Windows）
REM 调用 scripts/backup-db.py，备份到 backend/backups/
REM 备份不覆盖原数据库，也不覆盖已有备份。
REM ============================================================

cd /d "%~dp0.."

if not exist "backend\.venv\Scripts\python.exe" (
    echo [错误] 未找到后端虚拟环境 backend\.venv
    echo        请先安装后端依赖：python -m venv backend\.venv
    pause
    exit /b 1
)

echo 正在备份数据库...
backend\.venv\Scripts\python.exe scripts\backup-db.py --db backend\yilian_cet.db --out backend\backups

if errorlevel 1 (
    echo.
    echo [失败] 备份未完成，请检查上方错误信息。
) else (
    echo.
    echo [成功] 数据库备份完成，备份文件位于 backend\backups\
)
echo.
pause

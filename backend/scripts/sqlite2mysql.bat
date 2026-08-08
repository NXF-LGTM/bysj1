@echo off
REM ============================================================
REM  SQLite -^> MySQL 迁移工具
REM  调用: backend/apps/scripts/tools/sqlite2mysql.py
REM ============================================================
chcp 65001 >nul
echo ============================================================
echo   SQLite to MySQL Data Migration Tool
echo ============================================================
echo.

SET "SCRIPT_DIR=%~dp0"
SET "APPS_DIR=%SCRIPT_DIR%..\apps"
cd /d "%APPS_DIR%"

python --version >nul 2>&1
if errorlevel 1 ( echo [Error] Python 未安装 & pause & exit /b 1 )

echo [1/2] 检查迁移脚本: scripts\tools\sqlite2mysql.py
if not exist "scripts\tools\sqlite2mysql.py" (
    echo ERROR: 未找到 scripts\tools\sqlite2mysql.py
    pause
    exit /b 1
)

echo [2/2] 开始迁移...
uv run python scripts\tools\sqlite2mysql.py

echo.
echo ============================================================
echo  迁移流程执行完成（实际结果请查看上方日志）
echo ============================================================
pause

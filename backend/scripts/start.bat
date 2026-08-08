@echo off
REM ============================================================
REM  启动 Django 开发服务器
REM  脚本位置: backend/scripts/start.bat  -> Django 目录: backend/apps/
REM ============================================================
chcp 65001 >nul
SET "SCRIPT_DIR=%~dp0"
SET "APPS_DIR=%SCRIPT_DIR%..\apps"
cd /d "%APPS_DIR%"
echo [Django] 正在启动: 0.0.0.0:12340
echo [Django] 工作目录: %CD%
uv run manage.py runserver 0.0.0.0:12340

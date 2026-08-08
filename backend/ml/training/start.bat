@echo off
chcp 65001 >nul

echo Starting algorithm training system...
echo.

REM 进入脚本所在目录 (backend/ml/training/)，此处是独立的 uv 子项目根
cd /d "%~dp0"

echo.
echo [注意] 原 main/ui.py 入口文件已不存在，已回退到标准训练入口 main/train.py
echo Starting training pipeline...
call uv run python main\train.py

echo.
echo Press any key to exit...
pause

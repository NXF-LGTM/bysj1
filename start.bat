@echo off
title Typhoon System Launcher
color 0A

echo ========================================
echo      台风预测系统启动中...
echo ========================================
echo.

:: 启动后端
echo [1/2] Starting Django backend...
cd /d "%~dp0backend\server"
start "Backend" cmd /k "echo Backend running on port 12340 && .venv\Scripts\activate && python manage.py runserver 12340"

:: 等待后端启动
echo Waiting for backend...
timeout /t 5 /nobreak >nul
echo.

:: 启动前端
echo [2/2] Starting Vue frontend...
cd /d "%~dp0frontend"
start "Frontend" cmd /k "echo Frontend running on port 12341 && npm run dev"

:: 等待前端启动
echo Waiting for frontend...
timeout /t 8 /nobreak >nul
echo.

echo ========================================
echo           启动完成！
echo ========================================
echo.
echo   Frontend: http://127.0.0.1:12341
echo   Backend:  http://127.0.0.1:12340
echo.

:: 打开 Edge 无痕窗口
echo Opening Edge InPrivate window...
start msedge --inprivate http://127.0.0.1:12341/login

echo.
echo 按任意键关闭此窗口...
pause >nul
@echo off
chcp 65001 >nul
title Typhoon System - Environment Setup
color 0A

echo ========================================
echo     Typhoon Prediction System Setup
echo ========================================
echo.
echo This script will install all dependencies
echo and initialize the database.
echo.
echo Prerequisites:
echo   - Python 3.12+  (https://python.org)
echo   - Node.js 18+    (https://nodejs.org)
echo.

:: ==========================================
:: Step 0: Check prerequisites
:: ==========================================
echo [0/6] Checking prerequisites...

where python >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python not found! Please install Python 3.12+
    echo         https://www.python.org/downloads/
    pause
    exit /b 1
)
echo   Python found.

where node >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Node.js not found! Please install Node.js 18+
    echo         https://nodejs.org/
    pause
    exit /b 1
)
echo   Node.js found.

:: Check / install uv
where uv >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo   uv not found, installing...
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    if %ERRORLEVEL% NEQ 0 (
        echo [ERROR] Failed to install uv. Please install manually:
        echo         https://docs.astral.sh/uv/getting-started/installation/
        pause
        exit /b 1
    )
    echo   uv installed successfully.
) else (
    echo   uv found.
)

echo.
echo ========================================
echo All prerequisites satisfied!
echo ========================================
echo.

:: ==========================================
:: Step 1: Install algorithm dependencies
:: ==========================================
echo [1/6] Installing algorithm dependencies...
echo   This may take 10-30 minutes depending on network speed.
echo   (Includes PyTorch CUDA ~2.5GB)
echo.

cd /d "%~dp0backend\algorithm"
call uv sync
if %ERRORLEVEL% NEQ 0 (
    echo [WARNING] algorithm uv sync had issues. Check network / mirror.
)
cd /d "%~dp0"

echo.
echo [1/6] Algorithm dependencies done.
echo.

:: ==========================================
:: Step 2: Install server dependencies
:: ==========================================
echo [2/6] Installing server dependencies...
echo   This may take 5-10 minutes.
echo.

cd /d "%~dp0backend\server"
call uv sync
if %ERRORLEVEL% NEQ 0 (
    echo [WARNING] server uv sync had issues. Check network / mirror.
)
cd /d "%~dp0"

echo.
echo [2/6] Server dependencies done.
echo.

:: ==========================================
:: Step 3: Install frontend dependencies
:: ==========================================
echo [3/6] Installing frontend dependencies...

cd /d "%~dp0frontend"
call npm install --no-fund --no-audit
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] npm install failed.
    pause
    exit /b 1
)
cd /d "%~dp0"

echo.
echo [3/6] Frontend dependencies done.
echo.

:: ==========================================
:: Step 4: Django migrations
:: ==========================================
echo [4/6] Running Django migrations...

cd /d "%~dp0backend\server"
call uv run manage.py makemigrations users
call uv run manage.py makemigrations dataset
echo   Users and dataset migrations created.

call uv run manage.py migrate
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Database migration failed.
    pause
    exit /b 1
)
cd /d "%~dp0"

echo.
echo [4/6] Database migrations done.
echo.

:: ==========================================
:: Step 5: Import initial data
:: ==========================================
echo [5/6] Importing initial data...

cd /d "%~dp0backend\server"
if exist "..\data\" (
    echo   Importing dataset...
    call uv run python manage.py import_dataset --skip-if-exists
)
cd /d "%~dp0"

echo.
echo [5/6] Data import done.
echo.

:: ==========================================
:: Step 6: Create admin user
:: ==========================================
echo [6/6] Creating admin account...

cd /d "%~dp0backend\server"
call uv run manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('admin', 'admin@admin.com', 'admin') if not User.objects.filter(username='admin').exists() else print('Admin user already exists')"
cd /d "%~dp0"

echo.
echo [6/6] Admin account ready.
echo.

:: ==========================================
:: Done
:: ==========================================
echo ========================================
echo      Setup Complete!
echo ========================================
echo.
echo   Admin account: admin / admin
echo.
echo   To start the system, run: start.bat
echo.
echo ========================================
pause

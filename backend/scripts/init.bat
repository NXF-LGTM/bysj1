@echo on
REM ============================================================
REM  首次初始化: makemigrations -> migrate -> 导入数据 -> 创建超级用户
REM ============================================================
chcp 65001 >nul
SET "SCRIPT_DIR=%~dp0"
SET "APPS_DIR=%SCRIPT_DIR%..\apps"
cd /d "%~dp0"
cd /d "%APPS_DIR%"

call uv run manage.py makemigrations users
if errorlevel 1 pause & exit /b 1

if exist "modules\dataset" (
    echo Dataset module exists, executing makemigrations...
    call uv run manage.py makemigrations dataset
) else (
    echo Warning: modules\dataset folder missing, skipping
)

if exist "modules\prediction" (
    echo Prediction module exists, executing makemigrations...
    call uv run manage.py makemigrations prediction
) else (
    echo Info: no separate prediction migrations needed (model-less module)
)

call uv run manage.py migrate
if errorlevel 1 pause & exit /b 1

if exist "modules\dataset" (
    echo Importing typhoon dataset...
    call uv run python manage.py import_dataset --skip-if-exists
)

call uv run manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('admin', 'admin@admin.com', 'admin') if not User.objects.filter(username='admin').exists() else print('Admin user already exists')"
echo.
echo ============================================================
echo   初始化完成
echo   管理员账号: admin / admin  邮箱: admin@admin.com
echo ============================================================
pause

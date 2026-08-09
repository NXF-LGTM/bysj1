@echo on
REM ============================================================
REM  首次初始化: makemigrations database -> migrate -> 导入数据 -> 创建超级用户
REM  工作目录: backend/
REM ============================================================
chcp 65001 >nul
SET "SCRIPT_DIR=%~dp0"
SET "BACKEND_DIR=%SCRIPT_DIR%"
cd /d "%BACKEND_DIR%"

echo [1/4] 生成 database 迁移...
call uv run manage.py makemigrations database
if errorlevel 1 pause & exit /b 1

echo.
echo [2/4] 执行数据库迁移...
call uv run manage.py migrate
if errorlevel 1 pause & exit /b 1

echo.
echo [3/4] 导入台风基础数据集...
call uv run python manage.py import_dataset --skip-if-exists

echo.
echo [4/4] 创建管理员账号 (admin/admin)...
call uv run manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('admin', 'admin@admin.com', 'admin') if not User.objects.filter(username='admin').exists() else print('Admin user already exists')"

echo.
echo ============================================================
echo   初始化完成
echo   管理员账号: admin / admin  邮箱: admin@admin.com
echo ============================================================
pause

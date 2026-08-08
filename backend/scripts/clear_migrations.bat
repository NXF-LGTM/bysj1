@echo off
REM ============================================================
REM  清除迁移脚本 + 数据库文件（完全重建用）
REM ============================================================
chcp 65001 >nul
echo ========================================
echo  清除迁移脚本和数据库文件
echo ========================================
echo.

SET "SCRIPT_DIR=%~dp0"
SET "APPS_DIR=%SCRIPT_DIR%..\apps"
SET "BACKEND_DIR=%SCRIPT_DIR%.."
cd /d "%APPS_DIR%"

echo [1/5] 清除 modules\dataset 迁移脚本...
if exist "modules\dataset\migrations\000*.py" (
    del /q "modules\dataset\migrations\000*.py"
    echo     - ok
) else ( echo     - 无迁移文件 )

echo.
echo [2/5] 清除 modules\prediction 迁移脚本...
if exist "modules\prediction\migrations\000*.py" (
    del /q "modules\prediction\migrations\000*.py"
    echo     - ok
) else ( echo     - 无迁移文件 )

echo.
echo [3/5] 清除 modules\users 迁移脚本...
if exist "modules\users\migrations\000*.py" (
    del /q "modules\users\migrations\000*.py"
    echo     - ok
) else ( echo     - 无迁移文件 )

echo.
echo [4/5] 删除 SQLite 数据库文件 (storage\db\db.sqlite3)...
set "DB_FILE=%BACKEND_DIR%\storage\db\db.sqlite3"
if exist "%DB_FILE%" (
    del /f /q "%DB_FILE%" 2>nul
    if exist "%DB_FILE%" (
        echo     x 无法删除，文件可能被占用
    ) else ( echo     - ok, removed )
) else ( echo     - 文件不存在 )

REM 兼容旧位置
if exist "%APPS_DIR%\db.sqlite3" (
    echo     [兼容] 发现 apps\db.sqlite3 一并清除
    del /f /q "%APPS_DIR%\db.sqlite3" 2>nul
)

echo.
echo [5/5] 清除 API 导出文档 (storage\export\api-docs)...
if exist "%BACKEND_DIR%\storage\export\api-docs\api-schema.json" del /q "%BACKEND_DIR%\storage\export\api-docs\api-schema.json"
if exist "%BACKEND_DIR%\storage\export\api-docs\api-index.txt" del /q "%BACKEND_DIR%\storage\export\api-docs\api-index.txt"

echo.
echo ========================================
echo  清理完成！
echo ========================================
echo.
pause

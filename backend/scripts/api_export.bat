@echo off
REM ============================================================
REM  API Schema 导出工具（输出到 storage/export/api-docs/）
REM ============================================================
chcp 65001 >nul
set "SCRIPT_DIR=%~dp0"
set "APPS_DIR=%SCRIPT_DIR%..\apps"
set "OUT_DIR=%SCRIPT_DIR%..\storage\export\api-docs"
if not exist "%OUT_DIR%" mkdir "%OUT_DIR%"

echo ========================================
echo  Django API Export Tool
echo ========================================

set API_BASE=http://localhost:12340
set SCHEMA_URL=%API_BASE%/swagger/

echo Target URL: %SCHEMA_URL%
echo Output Dir: %OUT_DIR%

curl -s --connect-timeout 3 %SCHEMA_URL% >nul 2>&1
if errorlevel 1 (
    echo ERROR: 无法连接 %SCHEMA_URL%
    echo 请先启动 Django (scripts\start.bat)，且 Swagger 已开启
    pause
    exit /b 1
)

echo Django 服务已就绪

:start_export
echo.
echo Starting export...
echo.

:: [1/2] Schema JSON
echo [1/2] 导出 API Schema JSON...
curl -s %SCHEMA_URL% -H "Accept: application/json" -o "%OUT_DIR%\api-schema.json"
if errorlevel 1 ( echo ERROR: curl 失败 & pause & exit /b 1 )

for %%F in ("%OUT_DIR%\api-schema.json") do if %%~zF LSS 50 (
    echo Retry without Accept header...
    curl -s %SCHEMA_URL% -o "%OUT_DIR%\api-schema.json"
)
echo 成功: api-schema.json

:: [2/2] API Index TXT
echo.
echo [2/2] 生成 API 索引清单...
set "PY=%TEMP%\extract_django_index_%RANDOM%.py"

echo import json > "%PY%"
echo import sys >> "%PY%"
echo from datetime import datetime >> "%PY%"
echo import os >> "%PY%"
echo. >> "%PY%"
echo def extract_from_swagger2(data): >> "%PY%"
echo     count = 0 >> "%PY%"
echo     results = [] >> "%PY%"
echo     for path, methods in data.get("paths", {}).items(): >> "%PY%"
echo         for method, info in methods.items(): >> "%PY%"
echo             if method == "parameters": continue >> "%PY%"
echo             count += 1 >> "%PY%"
echo             info = info or {} >> "%PY%"
echo             summary = info.get("summary", info.get("description", "No description")) >> "%PY%"
echo             tags = info.get("tags", ["Uncategorized"]) >> "%PY%"
echo             tag_str = tags[0] if tags else "Uncategorized" >> "%PY%"
echo             results.append({ >> "%PY%"
echo                 "count": count, "method": method.upper(), "path": path, >> "%PY%"
echo                 "summary": summary, "tag": tag_str, >> "%PY%"
echo                 "loc": f"paths['{path}']['{method}']" }) >> "%PY%"
echo     return results, count >> "%PY%"
echo. >> "%PY%"
echo OUT_DIR = r"%OUT_DIR%" >> "%PY%"
echo try: >> "%PY%"
echo     with open(os.path.join(OUT_DIR, "api-schema.json"), "r", encoding="utf-8") as f: >> "%PY%"
echo         data = json.load(f) >> "%PY%"
echo     results, count = extract_from_swagger2(data) >> "%PY%"
echo     if count == 0: print("ERROR: schema empty"); sys.exit(1) >> "%PY%"
echo     out = os.path.join(OUT_DIR, "api-index.txt") >> "%PY%"
echo     with open(out, "w", encoding="utf-8") as f: >> "%PY%"
echo         f.write("=========================================\n") >> "%PY%"
echo         f.write("Django API Index\n") >> "%PY%"
echo         f.write("Export Time: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "\n") >> "%PY%"
echo         f.write("Server: %API_BASE%\n") >> "%PY%"
echo         f.write("=========================================\n\n") >> "%PY%"
echo         for r in results: >> "%PY%"
echo             f.write(f"[{r['count']}] {r['method']} {r['path']}\n") >> "%PY%"
echo             f.write(f"    Summary: {r['summary']}\n") >> "%PY%"
echo             f.write(f"    Tag: {r['tag']}\n\n") >> "%PY%"
echo         f.write("=========================================\n") >> "%PY%"
echo         f.write(f"Total: {count} APIs\n") >> "%PY%"
echo     print("api-index.txt generated") >> "%PY%"
echo except Exception as e: >> "%PY%"
echo     print("ERROR:", e); import traceback; traceback.print_exc(); sys.exit(1) >> "%PY%"

cd /d "%APPS_DIR%"
uv run python "%PY%"
set "ERR=%ERRORLEVEL%"
if exist "%PY%" del "%PY%"

echo.
echo ========================================
echo  导出完成
echo ========================================
if exist "%OUT_DIR%\api-schema.json" for %%F in ("%OUT_DIR%\api-schema.json") do echo   api-schema.json  %%~zF bytes
if exist "%OUT_DIR%\api-index.txt" for %%F in ("%OUT_DIR%\api-index.txt") do echo   api-index.txt    %%~zF bytes
echo.
echo Docs URLs:
echo   - %API_BASE%/swagger/
echo   - %API_BASE%/redoc/
pause

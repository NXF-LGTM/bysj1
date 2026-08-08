@echo off
cd /d "%~dp0"
uv run manage.py runserver 0.0.0.0:12340


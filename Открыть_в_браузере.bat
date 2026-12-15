@echo off
cd /d "%~dp0"
start "Энергетический расчёт" "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" "%~dp0src\serve_web.py"
timeout /t 1 /nobreak >nul
start "" "http://127.0.0.1:8765"

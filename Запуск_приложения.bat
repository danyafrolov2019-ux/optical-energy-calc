@echo off
chcp 65001 >nul
cd /d "%~dp0"

set "PY=%LocalAppData%\Programs\Python\Python312\python.exe"
if not exist "%PY%" set "PY=%LocalAppData%\Programs\Python\Python313\python.exe"
if not exist "%PY%" set "PY=%LocalAppData%\Programs\Python\Python311\python.exe"

if not exist "%PY%" (
  echo Python не найден.
  echo Установите Python 3 с https://www.python.org/downloads/
  pause
  exit /b 1
)

echo Запуск приложения...
start "" "%PY%" "%~dp0src\app_gui.py"

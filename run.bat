@echo off
chcp 65001 >nul
cd /d "%~dp0"

set "PY=%LocalAppData%\Programs\Python\Python312\python.exe"
if not exist "%PY%" set "PY=%LocalAppData%\Programs\Python\Python313\python.exe"
if not exist "%PY%" set "PY=%LocalAppData%\Programs\Python\Python311\python.exe"

if not exist "%PY%" (
  echo Python не найден.
  echo Установите Python с https://www.python.org/downloads/
  echo При установке отметьте "Add python.exe to PATH".
  pause
  exit /b 1
)

echo Использую: %PY%
echo.

"%PY%" -m pip install matplotlib -q
"%PY%" "%~dp0src\energy_calc.py" --plot %*
echo.
echo -----------------------------------------
echo Готово. Графики: docs\out\
echo Окно можно закрыть.
pause

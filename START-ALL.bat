@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if not exist ".venv\Scripts\python.exe" (
  echo Run INSTALL-ALL.bat first.
  if not defined FX_NO_PAUSE pause
  exit /b 1
)
set "PYTHONUTF8=1"
".venv\Scripts\python.exe" -B "installer\launch.py" all
if not "%errorlevel%"=="0" (
  if not defined FX_NO_PAUSE pause
  exit /b 1
)
exit /b 0

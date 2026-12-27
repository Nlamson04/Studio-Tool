@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0" || exit /b 1
set "PYTHONUTF8=1"
set "PYTHONPATH="
set "PYTHONHOME="
set "PY=.runtime\bootstrap\Scripts\python.exe"
if exist "%PY%" goto install
set "PY=.venv\Scripts\python.exe"
if exist "%PY%" goto install
where py.exe >nul 2>nul
if "%errorlevel%"=="0" goto launcher
set "PY=python.exe"
:install
"%PY%" -I -B -X utf8 "installer\skill.py"
goto result
:launcher
py -3 -I -B -X utf8 "installer\skill.py"
:result
if not "%errorlevel%"=="0" (
  echo Skill setup failed. Check the message above or run INSTALL-ALL.bat.
  if not defined FX_NO_PAUSE pause
  exit /b 1
)
if not defined FX_NO_PAUSE pause
exit /b 0

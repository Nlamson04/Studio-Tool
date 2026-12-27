@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (python setup.py --fetch %*) else (py -3 setup.py --fetch %*)
if errorlevel 1 echo Fetch failed. See README.md.
pause

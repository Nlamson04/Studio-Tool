@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (python setup.py) else (py -3 setup.py)
if errorlevel 1 echo Installation failed. See the error above.
pause

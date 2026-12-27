@echo off
setlocal
cd /d "%~dp0"
".venv\Scripts\python.exe" -B -m tests.smoke
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -B -m unittest discover -s tests -v
if errorlevel 1 goto failed
pause
exit /b 0
:failed
echo Tests failed.
pause
exit /b 1

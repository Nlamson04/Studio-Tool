@echo off
setlocal
cd /d "%~dp0"
set "PATH=%~dp0..\..\FFmpeg\bin;%PATH%"
".venv\Scripts\python.exe" -m studio.app --doctor
pause

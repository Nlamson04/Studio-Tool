@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0" || exit /b 1
title FX Studio - Windows x64
set "PYTHONUTF8=1"
set "PYTHONNOUSERSITE=1"
set "PYTHONPATH="
set "PYTHONHOME="
set "VIRTUAL_ENV="
set "UV_PYTHON_INSTALL_DIR=%CD%\.runtime\python"
set "UV_CACHE_DIR=%CD%\.runtime\uv-cache"
set "UV_NO_CONFIG=1"
set "UV_HTTP_TIMEOUT=120"
set "UV_PYTHON_PREFERENCE="
set "BOOT=.runtime\bootstrap\Scripts\python.exe"
set "UV=.runtime\uv-0.14.0\uv.exe"
set "UV_ZIP=.runtime\uv-0.14.0.zip"
set "UV_HASH=4599e5fcab7f4eb1c1524c2ead0a95f825971b5d32015cdc22477193b4b7e27f"
echo FX Studio - Cai dat tu dong Windows x64
echo Includes the FX Designer Studio Codex skill for this user. Use --no-skill to skip.
echo Full install: 8 models, 39.54 GiB. Allow 65-80 GiB free. Run again to resume.
if not exist "installer\install.py" (
  echo Missing installer\install.py. Clone or extract the entire project first.
  goto fail
)
if /i not "%PROCESSOR_ARCHITECTURE%"=="AMD64" if /i not "%PROCESSOR_ARCHITEW6432%"=="AMD64" (
  echo This installer requires Windows x64.
  goto fail
)
if not exist ".runtime\" mkdir ".runtime"
if exist "%UV%" goto python
echo [1/9] Downloading uv 0.14.0 for a private Python runtime...
"%SystemRoot%\System32\curl.exe" --fail --location --proto "=https" --proto-redir "=https" --retry 4 --connect-timeout 30 --max-time 600 -o "%UV_ZIP%" "https://github.com/astral-sh/uv/releases/download/0.14.0/uv-x86_64-pc-windows-msvc.zip"
if not "%errorlevel%"=="0" goto fail
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; $sha=[System.Security.Cryptography.SHA256]::Create(); $h=[BitConverter]::ToString($sha.ComputeHash([IO.File]::ReadAllBytes($env:UV_ZIP))).Replace('-',''); if ($h -ne $env:UV_HASH) { throw 'uv checksum mismatch' }"
if not "%errorlevel%"=="0" goto fail
if not exist ".runtime\uv-0.14.0\" mkdir ".runtime\uv-0.14.0"
"%SystemRoot%\System32\tar.exe" -xf "%UV_ZIP%" -C ".runtime\uv-0.14.0" uv.exe
if not "%errorlevel%"=="0" goto fail
:python
if exist "%BOOT%" goto install
echo [2/9] Preparing isolated Python 3.12 ...
"%UV%" venv --managed-python --python 3.12 ".runtime\bootstrap"
if not "%errorlevel%"=="0" goto fail
:install
"%BOOT%" -I -B -X utf8 -u "installer\install.py" %*
if not "%errorlevel%"=="0" goto fail
echo.
echo Completed.
if not defined FX_NO_PAUSE pause
exit /b 0
:fail
echo.
echo Setup incomplete. See the message above or .runtime\install.log. Run INSTALL-ALL.bat again.
if not defined FX_NO_PAUSE pause
exit /b 1

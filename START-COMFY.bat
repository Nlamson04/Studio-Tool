@echo off
setlocal EnableExtensions DisableDelayedExpansion
if defined COMFY_PYTHON goto manual
if not exist "%~dp0.runtime\device.json" goto manual
"%~dp0.venv\Scripts\python.exe" -B "%~dp0installer\launch.py" comfy "%~1"
if not "%errorlevel%"=="0" (
  if not defined FX_NO_PAUSE pause
  exit /b 1
)
exit /b 0
:manual
if not exist "%~dp0engines\ComfyUI\main.py" (
  echo Missing engines\ComfyUI\main.py. See docs\HUONG-DAN-STUDIO.md.
  if not defined FX_NO_PAUSE pause
  exit /b 1
)
cd /d "%~dp0engines\ComfyUI" || exit /b 1
if not defined COMFY_PYTHON set "COMFY_PYTHON=%USERPROFILE%\anaconda3\envs\fx-comfy\python.exe"
if exist ".venv\Scripts\python.exe" if "%COMFY_PYTHON%"=="%USERPROFILE%\anaconda3\envs\fx-comfy\python.exe" set "COMFY_PYTHON=%CD%\.venv\Scripts\python.exe"
if not exist "%COMFY_PYTHON%" (
  echo Set COMFY_PYTHON to the Python executable in your ComfyUI environment.
  if not defined FX_NO_PAUSE pause
  exit /b 1
)
set "HF_HUB_OFFLINE=1"
set "TRANSFORMERS_OFFLINE=1"
set "MODE=--cpu --cache-none --use-split-cross-attention"
if /I "%~1"=="gpu" set "MODE="
if /I "%~1"=="compact" set "MODE=--cpu --cache-none --use-split-cross-attention --fp16-unet --fast-disk"
if defined MODE (
  if not defined OMP_NUM_THREADS set "OMP_NUM_THREADS=4"
  if not defined MKL_NUM_THREADS set "MKL_NUM_THREADS=4"
)
if not defined FX_MANAGED_COMFY_PORT set "FX_MANAGED_COMFY_PORT=8188"
"%COMFY_PYTHON%" -B "%CD%\main.py" %MODE% --offline --disable-all-custom-nodes --disable-auto-launch --listen 127.0.0.1 --port "%FX_MANAGED_COMFY_PORT%"
if not "%errorlevel%"=="0" (
  echo ComfyUI stopped. Check the messages above.
  if not defined FX_NO_PAUSE pause
  exit /b 1
)

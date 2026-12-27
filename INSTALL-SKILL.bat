@echo off
setlocal
cd /d "%~dp0"
echo Install FX Designer Studio into your user Agent Skills directory. Existing FX skill will be backed up.
where py >nul 2>nul
if errorlevel 1 (python setup.py --install-skill) else (py -3 setup.py --install-skill)
pause

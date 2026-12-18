@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto deps
for %%V in (3.12 3.13 3.11 3.14) do (
  py -%%V -c "import sys" >nul 2>&1 && (
    py -%%V -m venv .venv
    goto deps
  )
)
python -c "import sys; assert (3,11) <= sys.version_info[:2] <= (3,14)" >nul 2>&1
if errorlevel 1 (
 echo Install Python 3.12 64-bit with Add Python to PATH enabled, then try again.
 goto fail
)
python -m venv .venv
:deps
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" goto fail
fc /b runtime.txt .venv\installed.txt >nul 2>&1
if not errorlevel 1 goto start
echo Installing packages. First run requires internet. Please wait...
"%PY%" -m pip install -r runtime.txt > install.log 2>&1
if errorlevel 1 goto fail
copy /y runtime.txt .venv\installed.txt >nul
:start
echo Keep this window open. Press Ctrl+C to stop IronPulse.
"%PY%" launch.py
if errorlevel 1 goto fail
exit /b 0
:fail
echo Startup failed. Check install.log or startup.log in this folder.
pause
exit /b 1

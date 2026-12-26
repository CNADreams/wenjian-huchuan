@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title PhoneShare Launcher

set "VENV=.venv"
set "PY="

where py >nul 2>nul
if not errorlevel 1 (
  py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3,9) else 1)" >nul 2>nul
  if not errorlevel 1 set "PY=py -3"
)
if not defined PY (
  where python >nul 2>nul
  if not errorlevel 1 (
    python -c "import sys; sys.exit(0 if sys.version_info >= (3,9) else 1)" >nul 2>nul
    if not errorlevel 1 set "PY=python"
  )
)
if not defined PY (
  echo.
  echo [PhoneShare] Python 3.9+ was not found.
  echo [PhoneShare] Please install Python 3.12 or 3.13 from https://www.python.org/downloads/windows/
  echo [PhoneShare] During installation, check "Add python.exe to PATH".
  echo.
  start "" "https://www.python.org/downloads/windows/"
  pause
  exit /b 1
)

if not exist "%VENV%\Scripts\python.exe" (
  echo [PhoneShare] Creating virtual environment...
  %PY% -m venv "%VENV%"
  if errorlevel 1 (
    echo [PhoneShare] Failed to create virtual environment.
    pause
    exit /b 1
  )
)

set "VPY=%VENV%\Scripts\python.exe"

"%VPY%" -c "import segno, pystray, PIL" >nul 2>nul
if errorlevel 1 (
  echo [PhoneShare] Installing dependencies...
  "%VPY%" -m pip install --disable-pip-version-check -r requirements.txt
  if errorlevel 1 (
    echo [PhoneShare] Default pip index failed, trying Tsinghua mirror...
    "%VPY%" -m pip install --disable-pip-version-check -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
  )
  "%VPY%" -c "import segno, pystray, PIL" >nul 2>nul
  if errorlevel 1 (
    echo [PhoneShare] Dependency installation failed. Check network and try again.
    pause
    exit /b 1
  )
)

"%VPY%" -u "tools\run_server.py" %*
set "CODE=%ERRORLEVEL%"
if not "%CODE%"=="0" pause
exit /b %CODE%

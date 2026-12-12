@echo off
cd /d "%~dp0"

rem Find Python: try "python", then the Windows "py" launcher.
set PY=python
%PY% --version >nul 2>&1
if errorlevel 1 set PY=py
%PY% --version >nul 2>&1
if errorlevel 1 (
  echo Python was not found. Install it from https://www.python.org/downloads/
  echo and tick "Add Python to PATH" during setup.
  pause
  exit /b 1
)

if not exist "index.html" (
  echo index.html is missing from this folder:
  echo %CD%
  echo Keep index.html, server.py and start.bat together in one folder.
  pause
  exit /b 1
)

%PY% -m pip install --upgrade flask yt-dlp
if errorlevel 1 (
  echo Could not install the required packages. Check your internet connection.
  pause
  exit /b 1
)

echo.
echo Starting... your browser will open at http://127.0.0.1:5000
echo Keep this window open while you download. Close it to stop.
%PY% server.py
pause

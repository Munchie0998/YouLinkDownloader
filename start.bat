@echo off
cd /d "%~dp0"
python -m pip install --upgrade flask yt-dlp
if errorlevel 1 (
  echo Could not install. Make sure Python is installed and on your PATH.
  pause
  exit /b 1
)
python server.py
pause

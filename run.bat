@echo off
if not "%1"=="min" start "" /min "%~f0" min & exit /b
cd /d %~dp0
set RUN_MINUTES=0
:loop
python app.py --run
if exist restart.flag (
  timeout /t 2 /nobreak >nul
  goto loop
)
exit

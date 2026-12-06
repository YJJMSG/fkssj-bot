@echo off
if not "%1"=="min" start "" /min "%~f0" min & exit /b
cd /d %~dp0
set RUN_MINUTES=3
python app.py --run
exit

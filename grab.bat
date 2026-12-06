@echo off
if not "%1"=="min" start "" /min "%~f0" min & exit /b
cd /d %~dp0
python app.py --grab
exit

@echo off
cd /d %~dp0
where python >nul 2>nul || (echo [ERROR] Python not found. Install Python 3.10+ and tick "Add Python to PATH". & pause & exit /b)
echo Installing dependencies...
python -m pip install -q -r requirements.txt || python -m pip install -q -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
echo Starting console...
python app.py
pause

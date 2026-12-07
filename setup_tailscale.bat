@echo off
cd /d %~dp0
set LOG=%~dp0tailscale_setup.log
echo ==== %date% %time% > "%LOG%"
set TS=C:\Program Files\Tailscale\tailscale.exe
if exist "%TS%" goto installed
echo [1] winget install >> "%LOG%"
winget install -e --id Tailscale.Tailscale --silent --accept-source-agreements --accept-package-agreements >> "%LOG%" 2>&1
if exist "%TS%" goto installed
echo [2] curl + msiexec >> "%LOG%"
curl -L -o "%TEMP%\tailscale-setup.msi" https://pkgs.tailscale.com/stable/tailscale-setup-latest-amd64.msi >> "%LOG%" 2>&1
msiexec /i "%TEMP%\tailscale-setup.msi" /quiet /norestart >> "%LOG%" 2>&1
if not exist "%TS%" (echo [FAIL] tailscale not installed >> "%LOG%" & exit /b)
:installed
echo [OK] installed >> "%LOG%"
timeout /t 8 /nobreak >nul
start "" /min cmd /c ""%TS%" up --unattended > "%~dp0tailscale_login.txt" 2>&1"
echo [port 8765] >> "%LOG%"
netstat -ano | findstr ":8765" >> "%LOG%"
echo [python processes] >> "%LOG%"
wmic process where "name='python.exe' or name='pythonw.exe'" get ProcessId,CommandLine >> "%LOG%" 2>&1
echo [done] >> "%LOG%"
exit

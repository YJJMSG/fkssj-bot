@echo off
cd /d %~dp0
set LOG=%~dp0switch_remote.log
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
 "$c = Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue;" ^
 "foreach ($x in $c) { $p = Get-CimInstance Win32_Process -Filter ('ProcessId=' + $x.OwningProcess);" ^
 "  'listener pid=' + $p.ProcessId + ' cmd=' + $p.CommandLine;" ^
 "  if ($p.CommandLine -match 'app\.py' -and $p.CommandLine -notmatch '--run') { Stop-Process -Id $p.ProcessId -Force; 'stopped old console' } }" > "%LOG%" 2>&1
timeout /t 2 /nobreak >nul
start "fkssj remote console" /min cmd /c remote.bat
timeout /t 6 /nobreak >nul
"C:\Program Files\Tailscale\tailscale.exe" ip -4 >> "%LOG%" 2>&1
"C:\Program Files\Tailscale\tailscale.exe" status >> "%LOG%" 2>&1
netstat -ano | findstr ":8765" | findstr LISTENING >> "%LOG%"
echo [done] >> "%LOG%"
exit

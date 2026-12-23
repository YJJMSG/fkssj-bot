@echo off
cd /d %~dp0
set LOG=%~dp0diag.log
echo === tailscale ip === > "%LOG%"
"C:\Program Files\Tailscale\tailscale.exe" ip -4 >> "%LOG%" 2>&1
echo === tailscale status === >> "%LOG%"
"C:\Program Files\Tailscale\tailscale.exe" status >> "%LOG%" 2>&1
echo === port 8765 === >> "%LOG%"
netstat -ano | findstr ":8765" >> "%LOG%"
echo === python procs === >> "%LOG%"
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name like 'python%%'\" | ForEach-Object { $_.ProcessId.ToString() + ' ' + $_.CommandLine }" >> "%LOG%" 2>&1
echo === firewall === >> "%LOG%"
powershell -NoProfile -Command "Get-NetFirewallRule | Where-Object { $_.DisplayName -like '*8765*' -or $_.DisplayName -like '*fkssj*' } | Format-Table DisplayName,Enabled,Direction,Action -AutoSize" >> "%LOG%" 2>&1
echo === local http === >> "%LOG%"
powershell -NoProfile -Command "try { (Invoke-WebRequest -UseBasicParsing -TimeoutSec 5 http://127.0.0.1:8765/).StatusCode } catch { $_.Exception.Message }" >> "%LOG%" 2>&1
echo [done] >> "%LOG%"
exit

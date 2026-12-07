@echo off
cd /d %~dp0
rem Allow port 8765 only from Tailscale addresses (100.64.0.0/10)
netsh advfirewall firewall show rule name="fkssj-bot 8765" >nul 2>nul || netsh advfirewall firewall add rule name="fkssj-bot 8765" dir=in action=allow protocol=TCP localport=8765 remoteip=100.64.0.0/10 >nul 2>nul || echo [WARN] Could not add firewall rule. Right-click remote.bat and "Run as administrator" once.
echo Starting console in remote mode...
python app.py --remote --no-browser
pause

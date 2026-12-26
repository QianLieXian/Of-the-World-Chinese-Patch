@echo off
setlocal
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoLogo -NoProfile -ExecutionPolicy Bypass -STA -File "%~dp0apply.ps1"
set "rc=%ERRORLEVEL%"
echo(
pause
exit /b %rc%

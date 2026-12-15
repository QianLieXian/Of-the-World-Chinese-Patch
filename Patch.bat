@echo off
setlocal DisableDelayedExpansion
chcp 65001 >nul
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0patch.ps1" "%~f1"
set "result=%errorlevel%"
if not defined OTW_NO_PAUSE pause
exit /b %result%

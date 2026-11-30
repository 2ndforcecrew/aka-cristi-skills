@echo off
powershell.exe -NoLogo -NoProfile -File "%~dp0install-chef.ps1"
set "CHEF_EXIT=%ERRORLEVEL%"
pause
exit /b %CHEF_EXIT%

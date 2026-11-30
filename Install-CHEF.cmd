@echo off
setlocal
set "CHEF_FLAGS="
if /I "%~1"=="--preview" set "CHEF_FLAGS=-Preview"
if not "%~2"=="" goto usage
if not "%~1"=="" if not defined CHEF_FLAGS goto usage
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoLogo -NoProfile -File "%~dp0install-chef.ps1" %CHEF_FLAGS%
set "CHEF_EXIT=%ERRORLEVEL%"
if not "%CHEF_EXIT%"=="0" echo If Windows blocked the script under its execution policy, use the approved signed installer or contact your administrator. 1>&2
if not defined CHEF_FLAGS pause
exit /b %CHEF_EXIT%
:usage
echo Usage: Install-CHEF.cmd [--preview] 1>&2
exit /b 2

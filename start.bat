@echo off
setlocal
pushd "%~dp0" || exit /b 1
powershell.exe -NoProfile -File ".\start.ps1"
set "status=%errorlevel%"
if not "%status%"=="0" pause
popd
exit /b %status%

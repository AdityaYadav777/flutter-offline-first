@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if %ERRORLEVEL%==0 (
  py -3 install.py %*
  exit /b %ERRORLEVEL%
)
where python >nul 2>nul
if %ERRORLEVEL%==0 (
  python install.py %*
  exit /b %ERRORLEVEL%
)
echo Python 3.9+ is required. Or run: npx flutter-offline-skill
exit /b 1

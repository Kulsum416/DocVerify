
@echo off
cd /d "%~dp0"

echo Starting DocVerify...
echo Keep this window open while using the application.

start "DocVerify Server" cmd /k ""%CD%\venv\Scripts\python.exe" app.py"

timeout /t 4 /nobreak >nul

start "" http://127.0.0.1:5000/login

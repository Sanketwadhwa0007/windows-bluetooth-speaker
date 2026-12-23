@echo off
cd /d "%~dp0"
.venv\Scripts\python.exe -m btspeaker %*
if errorlevel 1 pause

@echo off
cd /d "%~dp0"
python main.py --webots %*
if errorlevel 1 pause

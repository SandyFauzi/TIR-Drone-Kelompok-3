@echo off
cd /d "%~dp0"
python main.py --hitung
if errorlevel 1 pause

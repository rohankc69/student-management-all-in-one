@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1

cd /d "%~dp0"
echo Starting AI Student Prediction System Backend...
python dashboard_app_fixed.py
pause

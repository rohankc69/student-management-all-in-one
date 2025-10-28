# Start Backend Server with UTF-8 Encoding
$env:PYTHONIOENCODING="utf-8"
$env:PYTHONUTF8="1"

Write-Host "Starting AI Student Prediction System Backend..." -ForegroundColor Cyan
Write-Host "Setting UTF-8 encoding..." -ForegroundColor Gray

cd "c:\Users\kcroh\OneDrive\Desktop\AI for School Management System\backend"
python dashboard_app_fixed.py

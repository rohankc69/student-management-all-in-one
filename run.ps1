# Run Backend and Frontend Together
# This script opens both servers in separate windows

Write-Host "================================" -ForegroundColor Cyan
Write-Host "Starting AI Prediction System" -ForegroundColor Cyan
Write-Host "================================`n" -ForegroundColor Cyan

$currentDir = Get-Location

# Start Backend in new window
Write-Host "Starting Backend Server..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$currentDir\backend'; .\venv\Scripts\Activate.ps1; Write-Host 'Starting Flask Backend...' -ForegroundColor Green; python dashboard_app.py"

# Wait a bit for backend to start
Start-Sleep -Seconds 2

# Start Frontend in new window
Write-Host "Starting Frontend Server..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$currentDir\frontend'; Write-Host 'Starting React Frontend...' -ForegroundColor Green; npm run dev"

Write-Host "`n✓ Both servers are starting..." -ForegroundColor Green
Write-Host "`nBackend will be at: http://localhost:5000" -ForegroundColor Cyan
Write-Host "Frontend will be at: http://localhost:3000" -ForegroundColor Cyan
Write-Host "`nYour browser will automatically open the app." -ForegroundColor Yellow
Write-Host "`nPress Ctrl+C in each window to stop the servers." -ForegroundColor Gray
Write-Host "================================`n" -ForegroundColor Cyan

# Wait a bit more for servers to initialize
Start-Sleep -Seconds 5

# Open browser
Start-Process "http://localhost:3000"

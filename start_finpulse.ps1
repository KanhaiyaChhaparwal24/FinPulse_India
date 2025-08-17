# FinPulse India Startup Script
Write-Host "🚀 Starting FinPulse India Application..." -ForegroundColor Green
Write-Host "✨ Version: 2.0 - With Real-Time Market Data" -ForegroundColor Cyan
Write-Host ""

# Change to the project directory
$projectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $projectDir

# Check Python installation
Write-Host "🔍 Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ $pythonVersion detected" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python 3.8+" -ForegroundColor Red
    exit 1
}

# Check if dependencies are installed
Write-Host "🔍 Checking dependencies..." -ForegroundColor Yellow
try {
    python -c "import fastapi, yfinance, pandas" 2>$null
    Write-Host "✅ Core dependencies found" -ForegroundColor Green
} catch {
    Write-Host "⚠️  Some dependencies might be missing. Run 'pip install -r requirements.txt' if you encounter issues." -ForegroundColor Yellow
}

# Start Backend Server
Write-Host "🔧 Starting Backend Server with Real-Time Market Data..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$projectDir'; Write-Host '🚀 FinPulse India Backend Server' -ForegroundColor Green; Write-Host 'Real-time NIFTY/SENSEX data enabled' -ForegroundColor Cyan; Write-Host ''; python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload"

# Wait a moment for backend to start
Write-Host "⏳ Initializing backend services..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Start Frontend Server
Write-Host "🌐 Starting Frontend Server..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$projectDir\frontend'; Write-Host '🌐 FinPulse India Frontend Server' -ForegroundColor Green; Write-Host 'Modern Financial Dashboard' -ForegroundColor Cyan; Write-Host ''; python server.py"

# Wait a moment for frontend to start
Write-Host "⏳ Starting web interface..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

# Show success message
Write-Host ""
Write-Host "======================================================" -ForegroundColor Green
Write-Host "         FinPulse India Started Successfully!" -ForegroundColor Green
Write-Host "======================================================" -ForegroundColor Green
Write-Host ""
Write-Host "🌐 Frontend Dashboard: http://localhost:3000" -ForegroundColor White
Write-Host "📊 Backend API: http://localhost:8000" -ForegroundColor White
Write-Host "📚 API Documentation: http://localhost:8000/docs" -ForegroundColor White
Write-Host "🔄 API Redoc: http://localhost:8000/redoc" -ForegroundColor White
Write-Host ""
Write-Host "🚀 NEW FEATURES:" -ForegroundColor Cyan
Write-Host "  • Real-time NIFTY 50 and SENSEX data" -ForegroundColor White
Write-Host "  • Live market status (Open/Closed based on IST)" -ForegroundColor White
Write-Host "  • Dynamic price updates from Yahoo Finance" -ForegroundColor White
Write-Host "  • Indian stock market timing integration" -ForegroundColor White
Write-Host ""
Write-Host "📝 Notes:" -ForegroundColor Yellow
Write-Host "  • Market data updates every few seconds" -ForegroundColor Gray
Write-Host "  • Status shows OPEN/CLOSED based on Indian market hours (9:15 AM - 3:30 PM IST)" -ForegroundColor Gray
Write-Host "  • Real-time prices fetched from Yahoo Finance API" -ForegroundColor Gray
Write-Host ""
Write-Host "Press any key to exit..." -ForegroundColor Gray
$host.UI.RawUI.ReadKey("NoExit,IncludeKeyDown")

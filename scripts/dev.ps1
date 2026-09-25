# KIRA Development Runner for Windows
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host " Starting KIRA: Evidence-First Autonomous AI Task Agent   " -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

$root = (Get-Item -Path ".").FullName

# 1. Start Backend in separate window
Write-Host "[1/2] Launching FastAPI Backend on http://localhost:8000..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-ExecutionPolicy", "Bypass", "-NoExit", "-Command", "Set-Location '$root'; .\backend\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload --port 8000"

# 2. Start Frontend in separate window
Write-Host "[2/2] Launching Next.js Frontend on http://localhost:3000..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-ExecutionPolicy", "Bypass", "-NoExit", "-Command", "Set-Location '$root\frontend'; npm.cmd run dev"

Write-Host "`nKIRA services dispatched!" -ForegroundColor Cyan
Write-Host "  -> Frontend: http://localhost:3000" -ForegroundColor Yellow
Write-Host "  -> API Docs: http://localhost:8000/api/docs" -ForegroundColor Yellow
Write-Host "==========================================================" -ForegroundColor Cyan

# KIRA Automated Test Suite Runner (Windows PowerShell)
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host " Running Full KIRA Test Suite & Benchmarks                 " -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

# 1. Run Backend Pytest Suite
Write-Host "`n[1/3] Running Pytest Backend Suites..." -ForegroundColor Green
& "backend\.venv\Scripts\pytest.exe" -v backend\tests
if ($LASTEXITCODE -ne 0) {
    Write-Host "Pytest failed!" -ForegroundColor Red
    exit 1
}

# 2. Run Benchmark Evaluation Runner
Write-Host "`n[2/3] Running Evaluation Benchmarks..." -ForegroundColor Green
& "backend\.venv\Scripts\python.exe" "evaluation\evaluators\benchmark_runner.py"
if ($LASTEXITCODE -ne 0) {
    Write-Host "Benchmark runner failed!" -ForegroundColor Red
    exit 1
}

# 3. Test Frontend Next.js Build
Write-Host "`n[3/3] Checking Next.js Frontend Compilation..." -ForegroundColor Green
$prevDir = Get-Location
Set-Location "frontend"
& "npm.cmd" "run" "build"
$frontendExit = $LASTEXITCODE
Set-Location $prevDir

if ($frontendExit -ne 0) {
    Write-Host "Frontend build failed!" -ForegroundColor Red
    exit 1
}

Write-Host "`n==========================================================" -ForegroundColor Cyan
Write-Host " ALL SYSTEMS VERIFIED: 100% Tests & Builds Passed!        " -ForegroundColor Green
Write-Host "==========================================================" -ForegroundColor Cyan

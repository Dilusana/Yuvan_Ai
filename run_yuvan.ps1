$ErrorActionPreference = "Stop"

$PROJECT_ROOT = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $PROJECT_ROOT

$Host.UI.RawUI.WindowTitle = "Yuvan AI - Tamil Music Companion"

Write-Host "======================================"
Write-Host "       YUVAN AI VERSION 1.0"
Write-Host "======================================"

$PYTHON_EXEC = Join-Path $PROJECT_ROOT ".venv\Scripts\python.exe"

if (-not (Test-Path $PYTHON_EXEC)) {
    throw "Python virtual environment not found."
}

$DIST_INDEX = Join-Path $PROJECT_ROOT "dist\index.html"

if (-not (Test-Path $DIST_INDEX)) {
    Write-Host "Frontend build missing. Building..."
    npm run build

    if ($LASTEXITCODE -ne 0) {
        throw "Frontend build failed."
    }
}

Write-Host "Starting Yuvan AI backend..."

& $PYTHON_EXEC -m uvicorn server:app --host 127.0.0.1 --port 8000


$ErrorActionPreference = "Stop"

$Root = $PSScriptRoot
$Backend = Join-Path $Root "backend"
$Frontend = Join-Path $Root "frontend"

function Write-Step {
    param([string]$Message)
    Write-Host "`n[INFO] $Message" -ForegroundColor Cyan
}

function Test-Port {
    param([int]$Port)

    $Connection = Get-NetTCPConnection `
        -LocalPort $Port `
        -State Listen `
        -ErrorAction SilentlyContinue

    return [bool]$Connection
}

function Test-Health {
    param([string]$Url)

    try {
        $Response = Invoke-WebRequest `
            -Uri $Url `
            -UseBasicParsing `
            -TimeoutSec 5

        return ($Response.StatusCode -eq 200)
    }
    catch {
        return $false
    }
}

function Wait-Health {
    param(
        [string]$Name,
        [string]$Url,
        [int]$Timeout = 60
    )

    $Deadline = (Get-Date).AddSeconds($Timeout)

    while ((Get-Date) -lt $Deadline) {
        if (Test-Health -Url $Url) {
            Write-Host "$Name is ready." -ForegroundColor Green
            return
        }

        Start-Sleep -Seconds 2
    }

    throw "$Name did not become ready within $Timeout seconds."
}

Clear-Host

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "     KNOWLEDGE AI - STARTUP MANAGER" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# 1. Verify required commands

Write-Step "Checking required tools..."

foreach ($Tool in @("uv", "node", "npm", "ollama")) {
    if (-not (Get-Command $Tool -ErrorAction SilentlyContinue)) {
        throw "Required command not found: $Tool"
    }

    Write-Host "$Tool available." -ForegroundColor Green
}

# 2. Verify project configuration

Write-Step "Checking project configuration..."

$RequiredFiles = @(
    (Join-Path $Backend ".env"),
    (Join-Path $Backend "pyproject.toml"),
    (Join-Path $Frontend ".env.local"),
    (Join-Path $Frontend "package.json")
)

foreach ($File in $RequiredFiles) {
    if (-not (Test-Path $File)) {
        throw "Required file missing: $File"
    }
}

Write-Host "Project configuration verified." -ForegroundColor Green

# 3. PostgreSQL

Write-Step "Checking PostgreSQL..."

$Postgres = Get-Service `
    -Name "postgresql-x64-17" `
    -ErrorAction Stop

if ($Postgres.Status -ne "Running") {
    try {
        Start-Service -Name "postgresql-x64-17"
    }
    catch {
        throw "Start PostgreSQL from an administrator PowerShell terminal."
    }
}

if (-not (Test-Port -Port 5432)) {
    throw "PostgreSQL is not listening on port 5432."
}

Write-Host "PostgreSQL is running." -ForegroundColor Green

# 4. Ollama

Write-Step "Checking Ollama..."

if (-not (Test-Port -Port 11434)) {
    Start-Process `
        -FilePath "ollama" `
        -ArgumentList "serve"
}

Wait-Health `
    -Name "Ollama" `
    -Url "http://127.0.0.1:11434/api/tags"

$Models = Invoke-RestMethod `
    -Uri "http://127.0.0.1:11434/api/tags" `
    -TimeoutSec 5

if ($Models.models.name -notcontains "qwen2.5:3b") {
    throw "Required model qwen2.5:3b is not installed."
}

Write-Host "Local AI model available." -ForegroundColor Green

# 5. FastAPI

Write-Step "Starting FastAPI backend..."

if (-not (Test-Port -Port 1334)) {
    Start-Process `
        -FilePath "powershell.exe" `
        -WorkingDirectory $Backend `
        -ArgumentList @(
            "-NoExit",
            "-Command",
            "uv run uvicorn backend.main:app --host 127.0.0.1 --port 1334"
        )
}
else {
    Write-Host "Port 1334 is already occupied. Checking health."
}

Wait-Health `
    -Name "FastAPI" `
    -Url "http://127.0.0.1:1334/health"

Wait-Health `
    -Name "Database connection" `
    -Url "http://127.0.0.1:1334/health/db"

# 6. Next.js production build

Write-Step "Checking frontend production build..."

if (-not (Test-Path (Join-Path $Frontend ".next/BUILD_ID"))) {
    Push-Location $Frontend

    try {
        npm run build

        if ($LASTEXITCODE -ne 0) {
            throw "Frontend production build failed."
        }
    }
    finally {
        Pop-Location
    }
}

# 7. Next.js production server

Write-Step "Starting Next.js frontend..."

if (-not (Test-Port -Port 3000)) {
    Start-Process `
        -FilePath "powershell.exe" `
        -WorkingDirectory $Frontend `
        -ArgumentList @(
            "-NoExit",
            "-Command",
            "npm run start -- --hostname 127.0.0.1"
        )
}
else {
    Write-Host "Port 3000 is already occupied. Checking health."
}

Wait-Health `
    -Name "Next.js" `
    -Url "http://127.0.0.1:3000"

# 8. Open application

Write-Host "`n========================================" -ForegroundColor Green
Write-Host "    KNOWLEDGE AI IS READY" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green

Write-Host "Frontend : http://127.0.0.1:3000"
Write-Host "Backend  : http://127.0.0.1:1334"
Write-Host "Swagger  : http://127.0.0.1:1334/docs"
Write-Host "Ollama   : http://127.0.0.1:11434"
Write-Host "Database : localhost:5432"

Start-Process "http://127.0.0.1:3000"

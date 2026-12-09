
$ErrorActionPreference = "Stop"

function Stop-Application {
    param(
        [string]$Name,
        [int]$Port
    )

    Write-Host "`nChecking $Name..." -ForegroundColor Cyan

    $Connections = Get-NetTCPConnection `
        -LocalPort $Port `
        -State Listen `
        -ErrorAction SilentlyContinue

    if (-not $Connections) {
        Write-Host "$Name is already stopped." -ForegroundColor Yellow
        return
    }

    $ProcessIds = $Connections.OwningProcess |
        Sort-Object -Unique

    foreach ($ProcessId in $ProcessIds) {
        $Process = Get-CimInstance Win32_Process `
            -Filter "ProcessId = $ProcessId"

        if (-not $Process) {
            continue
        }

        Write-Host "Process ID: $ProcessId"
        Write-Host "Process name: $($Process.Name)"
        Write-Host "Command line: $($Process.CommandLine)"

        $Confirmation = Read-Host `
            "Confirm this is the Knowledge AI $Name process (Y/N)"

        if ($Confirmation -ne "Y") {
            Write-Host "Skipped $Name." -ForegroundColor Yellow
            continue
        }

        try {
            Stop-Process `
                -Id $ProcessId `
                -ErrorAction Stop

            Write-Host "$Name process stopped." `
                -ForegroundColor Green
        }
        catch {
            Write-Host "Unable to stop $Name." `
                -ForegroundColor Red
        }
    }

    Start-Sleep -Seconds 2

    $Remaining = Get-NetTCPConnection `
        -LocalPort $Port `
        -State Listen `
        -ErrorAction SilentlyContinue

    if ($Remaining) {
        Write-Host "Port $Port is still occupied." `
            -ForegroundColor Yellow
    }
    else {
        Write-Host "Port $Port is released." `
            -ForegroundColor Green
    }
}

Clear-Host

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "    KNOWLEDGE AI - SHUTDOWN MANAGER" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

Stop-Application -Name "Next.js" -Port 3000
Stop-Application -Name "FastAPI" -Port 1334

Write-Host "`nPostgreSQL and Ollama were left unchanged." `
    -ForegroundColor Cyan

Write-Host "`nShutdown routine finished." `
    -ForegroundColor Green

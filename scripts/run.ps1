Param(
    [switch]$Rebuild,
    [switch]$Start,
    [switch]$NoCache
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

Write-Host "Loading environment variables from .env..." -ForegroundColor Blue
$envFile = Join-Path (Split-Path $PSScriptRoot -Parent) ".env"
if (Test-Path $envFile) {
    Get-Content $envFile |
        Where-Object { $_ -match '=' -and -not $_.StartsWith('#') } |
        ForEach-Object {
            $key, $val = $_ -split '=', 2
            Set-Item -Path ("env:" + $key.Trim()) -Value $val.Trim()
        }
}
else {
    Write-Warning ".env file not found. Using defaults."
}

$composeCmd = "docker compose --project-name weather_grpc"

function Generate-ProtoFiles {
    Write-Host "Generating gRPC stubs in project root..." -ForegroundColor Yellow
    docker compose run --no-deps --rm weather_grpc_server `
        python -m grpc_tools.protoc -I=proto `
        --python_out=. --grpc_python_out=. proto/weather.proto
    Write-Host "? Proto files generated successfully in project root." -ForegroundColor Green
}

try {
    if ($Rebuild) {
        Write-Host "Rebuilding containers..." -ForegroundColor Yellow
        Invoke-Expression "$composeCmd down -v --remove-orphans"
        $buildCmd = "$composeCmd build"
        if ($NoCache) { $buildCmd += " --no-cache" }
        Invoke-Expression $buildCmd
        Generate-ProtoFiles
        Invoke-Expression "$composeCmd up -d"
    }
    elseif ($Start) {
        Write-Host "Starting containers..." -ForegroundColor Yellow
        Generate-ProtoFiles
        Invoke-Expression "$composeCmd up -d"
    }
    else {
        Write-Host "Building and starting containers..." -ForegroundColor Yellow
        $buildCmd = "$composeCmd build"
        if ($NoCache) { $buildCmd += " --no-cache" }
        Invoke-Expression $buildCmd
        Generate-ProtoFiles
        Invoke-Expression "$composeCmd up -d --force-recreate --remove-orphans"
    }

    Write-Host ""
    Write-Host "Containers running:" -ForegroundColor Green
    Invoke-Expression "$composeCmd ps"

    Write-Host ""
    Write-Host "Server: gRPC on port 50051" -ForegroundColor Cyan
    Write-Host "MongoDB: port 27017" -ForegroundColor Cyan
}
catch {
    Write-Host "Error during execution: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

Param(
    [switch]$Rebuild,
    [switch]$Start,
    [switch]$NoCache,
    [switch]$AppOnly
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

Write-Host "Loading environment variables from .env..."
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

$composeCmd = "docker compose -f docker-compose.yaml"

function Generate-ProtoFiles {
    Write-Host "Generating gRPC stubs in proto/ folder..."
    docker compose run --no-deps --rm weather_server `
        python -m grpc_tools.protoc -I=proto `
        --python_out=proto --grpc_python_out=proto proto/weather.proto

    # Patch the import so it points to proto.weather_pb2
    (Get-Content .\proto\weather_pb2_grpc.py) -replace 'import weather_pb2', 'from proto import weather_pb2' |
        Set-Content .\proto\weather_pb2_grpc.py

    Write-Host "Proto files generated and patched successfully in proto/."
}

try {
    if ($Rebuild) {
        Write-Host "Rebuilding containers..."
        Invoke-Expression "$composeCmd down --remove-orphans"
        $buildCmd = "$composeCmd build"
        if ($NoCache) { $buildCmd += " --no-cache" }
        Invoke-Expression $buildCmd
        Generate-ProtoFiles
        Invoke-Expression "$composeCmd up -d"
    }
    elseif ($AppOnly) {
        Write-Host "Rebuilding only app containers (keeping Mongo running)..."
        docker compose stop weather_server gateway
        $buildCmd = "$composeCmd build weather_server gateway"
        if ($NoCache) { $buildCmd += " --no-cache" }
        Invoke-Expression $buildCmd
        Generate-ProtoFiles
        docker compose up -d weather_server gateway
    }
    elseif ($Start) {
        Write-Host "Starting containers..."
        Generate-ProtoFiles
        Invoke-Expression "$composeCmd up -d"
    }
    else {
        Write-Host "Building and starting containers..."
        $buildCmd = "$composeCmd build"
        if ($NoCache) { $buildCmd += " --no-cache" }
        Invoke-Expression $buildCmd
        Generate-ProtoFiles
        Invoke-Expression "$composeCmd up -d --force-recreate --remove-orphans"
    }

    Write-Host ""
    Write-Host "Containers running:"
    Invoke-Expression "$composeCmd ps"

    Write-Host ""
    Write-Host "Service endpoints:"
    Write-Host "  gRPC Server:   localhost:50051"
    Write-Host "  Gateway (API): http://localhost:8000"
    Write-Host "  MongoDB:       localhost:27017"
}
catch {
    Write-Host "Error during execution: $($_.Exception.Message)"
    exit 1
}

#Requires -Version 7.3
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
Set-Location "$PSScriptRoot/.."
if (!(Get-Command docker -ErrorAction SilentlyContinue)) { throw 'Install Docker Desktop with Compose v2.' }
docker info --format '{{.OSType}}' | Out-Null
docker compose config -q

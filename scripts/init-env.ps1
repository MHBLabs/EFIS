# Requires PowerShell 7
#Requires -Version 7.0
$ErrorActionPreference = 'Stop'
Set-Location "$PSScriptRoot/.."
if (!(Test-Path .env)) {
    $template = Get-Content -Raw .env.example
    foreach ($key in 'EFIS_SECRET_KEY','POSTGRES_PASSWORD') {
        $bytes = [byte[]]::new(48)
        [Security.Cryptography.RandomNumberGenerator]::Fill($bytes)
        $template = $template.Replace("$key=", "$key=" + [Convert]::ToBase64String($bytes))
    }
    New-Item -ItemType File -Path .env -Value $template | Out-Null
}

#Requires -Version 7.3
. "$PSScriptRoot/common.ps1"
New-Item -ItemType Directory -Force backups | Out-Null
$name = "efis-$([guid]::NewGuid().ToString('N')).dump"
try {
    docker compose exec -T db sh -ec 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc -f "$1" && pg_restore --list "$1" >/dev/null' sh "/tmp/$name"
    docker compose cp "db:/tmp/$name" "backups/$name"
    Get-FileHash "backups/$name" | Format-List
} finally {
    docker compose exec -T db rm -f "/tmp/$name"
}

#Requires -Version 7.3
param([Parameter(Mandatory)][string]$Dump)
$file = (Resolve-Path -LiteralPath $Dump -ErrorAction Stop).Path
. "$PSScriptRoot/common.ps1"
$db = "restore_$([guid]::NewGuid().ToString('N'))"
Write-Host "Restoring trusted backup into isolated database $db"
try {
    docker compose cp $file "db:/tmp/$db.dump"
    docker compose exec -T db sh -ec 'createdb -U "$POSTGRES_USER" "$1" && pg_restore --exit-on-error --single-transaction --no-owner -U "$POSTGRES_USER" -d "$1" "/tmp/$1.dump"' sh $db
    docker compose exec -T -e "POSTGRES_DB=$db" backend python manage.py audit_market
} finally {
    docker compose exec -T db rm -f "/tmp/$db.dump"
}

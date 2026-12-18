#Requires -Version 7.3
param([switch]$Collect)
& "$PSScriptRoot/init-env.ps1"
. "$PSScriptRoot/common.ps1"
$config = docker compose config --format json | ConvertFrom-Json
foreach ($name in 'frontend','backend') {
    $port = [int]$config.services.$name.ports[0].published
    if (!(docker compose ps -q --status running $name)) {
        $listener = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback,$port)
        try { $listener.Start() } catch { throw "Port $port unavailable. Adjust .env." }
        finally { $listener.Stop() }
    }
}
docker compose up --build -d
docker compose exec -T backend python manage.py migrate --noinput
docker compose up --wait --wait-timeout 120
if ($Collect) { docker compose exec -T backend python manage.py collect --provider all }
docker compose ps

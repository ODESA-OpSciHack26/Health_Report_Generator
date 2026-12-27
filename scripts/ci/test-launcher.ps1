$ErrorActionPreference = 'Stop'
$app = Join-Path $env:RUNNER_TEMP 'Health Report'
New-Item -Path $app -ItemType Directory -Force | Out-Null
Copy-Item start.ps1 $app
New-Item -Path "$app/report-amd64.tar.gz" -ItemType File | Out-Null
$global:LASTEXITCODE = 0
$global:trace = @()
function docker {
    $global:trace += ($args -join ' ')
    if ($args[0] -eq 'info') { 'linux/x86_64' }
    if ($args[1] -eq 'exec') { 'test_only' }
}
function Start-Process {
    if ($args[0] -ne 'http://127.0.0.1:8080/?token=test_only') { throw 'Unexpected URL' }
    $global:opened = $true
}
& "$app/start.ps1"
if (!$global:opened -or !($global:trace -contains 'load -i report-amd64.tar.gz') -or
    !($global:trace -match 'up .*--wait ')) { throw 'Launcher sequence failed' }

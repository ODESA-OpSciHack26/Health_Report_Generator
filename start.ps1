$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
function Invoke-Engine {
    & docker @args
    if ($LASTEXITCODE -ne 0) {
        throw "Docker failed. Check Docker Desktop, Linux containers, Compose v2 and port 8080. See docker compose logs report."
    }
}
Invoke-Engine compose version
$platform = Invoke-Engine info --format '{{.OSType}}/{{.Architecture}}'
switch -Regex ($platform) {
    '^linux/(x86_64|amd64)$' { $arch = 'amd64' }
    '^linux/(aarch64|arm64)$' { $arch = 'arm64' }
    default { throw 'Switch Docker Desktop to Linux containers (AMD64 or ARM64).' }
}
Remove-Item Env:DOCKER_DEFAULT_PLATFORM -ErrorAction SilentlyContinue
foreach ($name in 'inputs','custom-blocks','outputs') {
    New-Item -Path $name -ItemType Directory -Force | Out-Null
}
$archive = "report-$arch.tar.gz"
if (Test-Path -LiteralPath $archive) {
    Invoke-Engine load -i $archive
} elseif (Test-Path -LiteralPath 'Dockerfile.report') {
    Invoke-Engine compose build report
} else {
    throw "Download the $arch bundle and extract it completely."
}
Invoke-Engine compose up -d --no-build --pull never --wait --wait-timeout 300 report
$token = Invoke-Engine compose exec -T report cat /results/workbench/sessions/access-token.txt
if ($token -isnot [string] -or $token -cnotmatch '^[a-zA-Z0-9_-]+$') {
    throw 'Invalid sign-in response.'
}
Start-Process "http://127.0.0.1:8080/?token=$token"

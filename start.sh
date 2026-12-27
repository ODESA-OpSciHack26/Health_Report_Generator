#!/bin/sh
set -eu
cd "$(dirname "$0")"
fail() { printf '%s\n' "$1" >&2; exit 1; }
docker compose version >/dev/null 2>&1 || fail "Install Docker with Compose v2."
platform=$(docker info --format '{{.OSType}}/{{.Architecture}}') || fail "Start Docker and try again."
case "$platform" in
    linux/x86_64|linux/amd64) arch=amd64 ;;
    linux/aarch64|linux/arm64) arch=arm64 ;;
    *) fail "Use a Linux container engine on AMD64 or ARM64." ;;
esac
unset DOCKER_DEFAULT_PLATFORM
mkdir -p inputs custom-blocks outputs
if [ -f "report-$arch.tar.gz" ]; then
    docker load -i "report-$arch.tar.gz"
elif [ -f Dockerfile.report ]; then
    docker compose build report
else
    fail "Download the $arch bundle and extract it completely."
fi
docker compose up -d --no-build --pull never --wait --wait-timeout 300 report ||
    fail "Startup failed. Check port 8080 and run docker compose logs report."
token=$(docker compose exec -T report cat /results/workbench/sessions/access-token.txt)
case "$token" in ''|*[!a-zA-Z0-9_-]*) fail "Invalid sign-in response." ;; esac
url="http://127.0.0.1:8080/?token=$token"
if [ "$(uname -s)" = Darwin ]; then
    open "$url" && exit 0
elif command -v xdg-open >/dev/null 2>&1; then
    xdg-open "$url" && exit 0
fi
printf '%s\n' 'No browser opened. Follow the private sign-in instructions in README.md.'

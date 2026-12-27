#!/usr/bin/env bash
# Reproduce and verify the bundled data without a network connection.
set -euo pipefail
cd "$(dirname "$0")/../.."
docker compose build report
image=health-report:v3
docker image inspect "$image" --format 'Image: {{.Id}}, bytes: {{.Size}}'
docker compose run --rm report generate --all
docker compose run --rm report verify

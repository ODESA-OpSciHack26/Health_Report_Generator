#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
exec python scripts/health_pipeline/cli.py generate --all --data-root "${1:-data/reference}" --out "${2:-results}"

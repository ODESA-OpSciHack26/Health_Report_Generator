# Installation

## Docker

Use Linux/amd64, Docker with BuildKit and Compose v2. For rootless Docker, run `docker info --format '{{json .SecurityOptions}}'` as your normal account and check for rootless. Follow the [Docker rootless setup](https://docs.docker.com/engine/security/rootless/) if needed. Do not run the application with sudo.

Run `docker compose build report` from the checkout. Follow the [README](../README.md) to start the application. The runtime is UID/GID 10001, with a read-only root filesystem, no extra capabilities, a temporary /tmp and a named results volume. The port is published on loopback only. Never expose this single-user application to an untrusted network.

## Native development

Use Python 3.11 (at least 3.11.6). On Debian install libpangoft2-1.0-0, libharfbuzz-subset0 and fonts-dejavu-core. The runtime contract is workflow/toolchain.json.

```sh
python3.11 -m venv .venv
. .venv/bin/activate
pip install --require-hashes -r scripts/health_pipeline/requirements.lock.txt
python scripts/health_pipeline/cli.py serve
```

The native token file is results/workbench/sessions/access-token.txt. Append its contents as the token query parameter to the local URL. Use a private directory on a single-user machine.

## Storage

Use inputs/ for mapped input folders and recipes, and custom-blocks/ for local Markdown. These are mounted read-only. The checked-in example is shared, but extra files are ignored by Git. Do not commit sensitive inputs. Stopping the service does not delete its volume; a volume removal would also destroy saved work.

# Installation

## Docker

The Docker engine must run Linux containers (AMD64 or ARM64) with Compose 2.20+. Check with `docker info --format '{{.OSType}}/{{.Architecture}}'`. Choose amd64 for x86_64 or amd64, arm64 for aarch64 or arm64. Use a local Docker context, not a remote server. Keep port 8080 free.

- Windows: start [Docker Desktop with WSL 2](https://docs.docker.com/desktop/features/wsl/) in Linux container mode. Extract to a short local path. Run start.bat, or use .\start.ps1 in an approved PowerShell environment. If script execution is restricted by policy, use the manual Compose commands below.
- macOS: use Docker Desktop and the native image for your Mac. If the executable bit is missing, run `sh start.command` from Terminal in the extracted folder. Only use a trusted download and follow your organisation's policies for downloaded scripts.
- Linux: run `sh start.sh`. For rootless Docker, run `docker info --format '{{json .SecurityOptions}}'` as your normal account and check for rootless. Follow the [Docker rootless setup](https://docs.docker.com/engine/security/rootless/) if needed. Do not run the application with sudo. With rootless user mapping, mounted files must be readable by container UID 10001.

For a prebuilt bundle, use the launcher or run `docker load -i report-amd64.tar.gz` (substitute arm64 as appropriate), then `docker compose up -d --no-build --pull never --wait --wait-timeout 300`. See the README for manual sign-in. The launcher reloads the bundled image each time. For an offline restart of an already installed image use the manual up command. If startup fails check `docker compose logs report` and desktop folder-sharing permissions.

For source builds only, run `docker compose build report` from the checkout with BuildKit. Follow the [README](../README.md) to start the application. The runtime is UID/GID 10001, with a read-only root filesystem, no extra capabilities, a temporary /tmp and a named results volume. The port is published on loopback only. Never expose this single-user application to an untrusted network. Non-root execution inside Docker Desktop does not mean its daemon runs in Linux rootless mode.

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

Use the same project folder on restart: Compose names the volume after the project. Keep this folder private. Download individual packages in the browser or, after batch generation with the service running, use `docker compose cp report:/results/reports ./outputs/`. Move only the exported files, inputs and custom Markdown between hosts. Do not copy the sessions folder or the access token. Use `docker compose down` without -v to retain saved work.

Use inputs/ for mapped input folders and recipes, and custom-blocks/ for local Markdown. These are mounted read-only. The checked-in example is shared, but extra files are ignored by Git. Do not commit sensitive inputs. Stopping the service does not delete its volume; a volume removal would also destroy saved work.

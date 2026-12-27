# Health Report Generator v3

Build audience-specific HTML and PDF reports from Swiss FOPH infectious disease exports. This is the design/v3 development branch based on release/v2.0.0-rc.1, not a published release. Python replaces R and Quarto. Each section is a Markdown block rather than a branch of a shared report template.

## Quick start

Start Docker with Linux containers and Compose v2 (2.20 or later). Use Docker Desktop on Windows or macOS, or Docker Engine on Linux. No host Python, R or Quarto is needed.

1. Open a successful [design/v3 validation run](https://github.com/ODESA-OpSciHack26/Health_Report_Generator/actions/workflows/validate.yml?query=branch%3Adesign%2Fv3) while signed in to GitHub. Under Artifacts, select **health-report-v3-amd64** for Intel/AMD or **health-report-v3-arm64** for Apple Silicon or Linux ARM64. Windows on Arm requires a working Linux ARM64 Docker engine.
2. Extract the downloaded ZIP and the Health-Report ZIP inside it into a private writable folder. Leave the report tar.gz inside intact.
3. On Windows run **start.bat**. On macOS open **start.command**. On Linux run **sh start.sh**. The launcher loads the local image, prepares the reference data and opens the private browser session. Leave Docker running. Stop with `docker compose down` in that folder.

See [installation](docs/installation.md) for operating-system permissions, storage and troubleshooting. The bundles expire after seven days. If unavailable, use the source checkout below and run the launcher there instead. Only the first source build requires downloading dependencies; the bundled reference snapshot runs offline.

### Build from source

```sh
git clone https://github.com/ODESA-OpSciHack26/Health_Report_Generator.git
cd Health_Report_Generator
git switch design/v3
docker compose up --build -d
docker compose logs -f report
```

When the composer reports that it is ready, stop following logs with Ctrl+C. If the browser did not open, use the following local command in a Unix shell. In PowerShell run `Start-Process ("http://127.0.0.1:8080/?token=" + (docker compose exec -T report cat /results/workbench/sessions/access-token.txt))`. Do not share the URL. The application listens on localhost port 8080 and rotates the token on restart.

```sh
printf 'http://127.0.0.1:8080/?token=%s\n' "$(docker compose exec -T report cat /results/workbench/sessions/access-token.txt)"
```

Choose an audience, drag blocks into order, select a section to edit its settings and preview the report. Save a recipe to reuse it. Export HTML + PDF and download package.zip to keep the evidence, methods and provenance together. Use **CSV & advanced editor** for the original guided workflows.

## Batch reports

```sh
docker compose run --rm report generate --all
docker compose run --rm report verify
mkdir -p results
docker compose cp report:/results/reports ./results/
```

Compose stores outputs in a named volume, not in your checkout. The copy command uses the service started above. Native users can run `bash scripts/health_pipeline/run_all.sh` after [installation](docs/installation.md).

- `results/reports/researcher/report.html`
- `results/reports/health_institution/report.html`
- `results/reports/public/report.html`

Each folder also contains report.pdf, methods.html, methods.pdf, recipe.json, data and provenance. Reports describe notifications, not infections. Differences are descriptive and can reflect changes in testing or reporting.

## Maintainers

- [Create or customise a block](docs/composer.md) and [run custom recipes](docs/report-generation.md)
- [Reproduce results](docs/reproducibility.md) and [troubleshoot](docs/troubleshooting.md)
- [Scientific limitations](docs/limitations.md), [data attribution](data/README.md) and [citation](CITATION.cff)

The code is MIT-licensed. The data have separate terms. The checked-in Apache ECharts distribution includes its license and notice in scripts/health_pipeline/vendor.

# Health Report Generator v3

Build audience-specific HTML and PDF reports from Swiss FOPH infectious disease exports. This is the design/v3 development branch based on release/v2.0.0-rc.1, not a published release. Python replaces R and Quarto. Each section is a Markdown block rather than a branch of a shared report template.

## Quick start

Use Docker Compose on Linux/amd64. The first build needs internet access. The bundled reference snapshot works offline.

```sh
git clone https://github.com/ODESA-OpSciHack26/Health_Report_Generator.git
cd Health_Report_Generator
git switch design/v3
docker compose up --build -d
docker compose logs -f report
```

When the composer reports that it is ready, stop following logs with Ctrl+C. Run this command locally to print your private sign-in URL, then open it in a browser. Do not share the URL. The application listens on localhost port 8080 and rotates the token on restart.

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

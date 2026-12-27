# Report generation

| Route | Entry point | HTML | PDF |
|---|---|---|---|
| All audiences | docker compose run --rm report generate --all | Yes | Yes |
| Custom v3 recipe | docker compose run --rm report generate --recipe /inputs/example.yaml | Yes | Yes |
| Browser builder | Export HTML + PDF | Yes | Yes |
| Advanced composer / mapped CSV | /advanced or tabular_run.py | Yes | No |

Use researcher, health_institution or public. A minimal inputs/example.yaml:

```yaml
audience: researcher
blocks:
  - {block: intro, instance_id: opening}
  - {block: series-trend, instance_id: example, topic: campylobacteriosis, measure: cases, years: [2021, 2025]}
  - {block: text, instance_id: note, parameters: {text: "Local observations only."}}
  - {block: limitations, instance_id: limits}
  - {block: reproduction, instance_id: evidence}
```

A browser-saved JSON recipe works as well. Choose a separate output directory to keep an earlier release intact: add `--out /results/custom` to both generate and verify. Run one writer per output directory. The methods page links the saved analysis. Retain the folder structure.

## Data

Pass `--data-root /inputs/my-exports` for another tree of IDD data.csv files and their metadata. The bundled snapshot remains unchanged. The optional online command `docker compose run --rm report sync` writes refreshed files to /results/synced. Select them explicitly with `--data-root /results/synced` for the next build. Never substitute changed inputs in a historical release.

## Supplied tables

The mapped-table CLI validates the checksum and mapping before making an HTML-only package. Run natively from the checkout:

```sh
python scripts/health_pipeline/tabular_run.py build --input examples/tabular/observations.csv --request examples/tabular/request.json --output results/mapped
python scripts/health_pipeline/tabular_run.py verify --output results/mapped
```

Only Python rendering is supported in v3. The retired Shiny packages are not generated.

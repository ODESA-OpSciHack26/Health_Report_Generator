# v3 development notes

Branch design/v3 is based on release/v2.0.0-rc.1. It is not a tagged release. Scientific data contracts are retained, not the former rendering commands or visual layout.

The Python CLI replaces Snakemake. Markdown blocks, Jinja2, bundled ECharts and WeasyPrint replace the R, Quarto, Shiny and TeX stack. Copy saved work before changing versions. Use [installation](docs/installation.md), [report generation](docs/report-generation.md) and [limitations](docs/limitations.md) for the supported routes. Earlier pilot artifacts are not regenerated.

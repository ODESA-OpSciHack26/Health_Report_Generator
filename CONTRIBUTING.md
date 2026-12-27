# Contributing

Use [native setup](docs/installation.md), then install pytest and the development lint tools: `pip install pytest==9.2.0 -r scripts/ci/requirements-lint.txt`. Run `ruff check .` and `python -m pytest -q` from the root. Node is needed for browser DOM harness tests.

See [block authoring](docs/composer.md). Add tests for missing values, disclosure, input validity, numerical changes and offline rendering. Check all three outputs and [reproducibility](docs/reproducibility.md). Do not commit private data, tokens, local reports or runtime libraries.

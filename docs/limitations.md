# Limitations

These apply to every audience. Reports state the ones relevant to reading the numbers; this page adds the technical and project limits.

## Interpreting the data

- **Notifications are not infections.** Counts are officially reported cases. Testing, clinician awareness and reporting practice affect them. A rise can mean more disease, more testing, or both.
- **Descriptive only.** Changes are percentage differences against a reference year. There are no significance tests, confidence intervals or causal claims.
- **Influenza dominates the viral group.** The viral change is +124% (2025 vs 2019) with influenza and −3% without it. The researcher sensitivity block shows both. The data cannot explain why.
- **Recent years can be revised.** The publisher may update counts as late notifications arrive. The snapshot id pins exactly which release a report used.
- **Small numbers.** Percentages for diseases with few cases swing widely. Inspect counts alongside percentages.
- **Excluded series.** COVID-19 (no 2019 baseline) and AIDS (a stage of HIV) are left out of group totals. Sentinella estimates are shown as context and never added to mandatory notifications. Series that fail completeness rules (incomplete year or months, missing population, missing `dataComplete`) are excluded and recorded in selection.csv.
- **Classification is curated by the project team.** `pathogen_class.csv` assigns diseases to viral or bacterial; no external scientific review has been recorded. Unclassified datasets are excluded rather than guessed.
- **Rates differ slightly from publisher rates**, which use unrounded figures.

## Scope

- **National totals only** (Switzerland plus Liechtenstein, `CHFL`). The schema accepts `CH` or `CHFL`. Canton-level series exist for some diseases but not all selected ones, so no canton view was invented. A Switzerland-only scope would drop influenza (no complete 2019 baseline) and change the viral headline, so it is not used.
- **Annual comparison only.** No weekly alert levels, seasonal thresholds, age or sex breakdowns, or maps.
- **The operational report is not an outbreak detector.** It shows saved observations and does not replace local surveillance.

## Reproducibility and scope

Keep the snapshot, recipe, custom definitions, code and runtime together. The MIT licence applies to the code, not the source data. User-entered charts and text can be wrong even when their hashes verify. Review them before sharing. The builder is a local single-user application; it is not a deployment for confidential clinical records. English is the only bundled language. Advanced editor layout settings may differ from the retired renderer.

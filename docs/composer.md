# Author a report block

A report is an ordered list of instances. A block is a reusable definition. The three [presets](../scripts/health_pipeline/config/presets) choose instances; stakeholder JSON controls the underlying analysis. Keep display options out of the statistical configuration.

## Add a local section without rebuilding

Copy [example.md](../custom-blocks/example.md) to custom-blocks/field-note.md and give it a unique id. For example:

```markdown
---
id: field-note
title: Field notes
version: "1.0.0"
locale: en
parameters:
  note: No changes recorded.
---
**Collection conditions**

{{ note }}
```

Reload the builder, click Field notes in the Local group, edit the note, and move the section using the arrows or drag handle. Duplicate it to create a second instance. Save the recipe separately from your package. Imported JSON recipes refer to block ids, so keep the corresponding files. No source editor is needed.

Use a lower-case id with letters, digits or hyphens. Use plain string defaults and simple placeholders such as {{ note }}, {{ question }} or {{ snapshot }}. Mounted files support Markdown, not raw HTML, Jinja expressions, executable code, images or remote content. A mounted analysis.py is never run. Keep definitions under 64 KiB and avoid duplicate ids. Use the chart or table blocks to enter CSV data with a header. A chart takes one label column and one finite number column. User-entered figures are not validated surveillance findings.

## Ship a trusted block

Put a standalone Markdown definition in blocks/generic or blocks/epidemiology. For calculated content use a directory with block.md and analysis.py, as in [group totals](../blocks/epidemiology/group-totals). The registry calls analyse(ctx, entry) for that definition. Return scalar fields for the template or columns and rows for {{ table }} and label/value pairs in plot for {{ chart }}. Always use verified saved metrics and a shared statistical function rather than calculating from formatted strings.

Built-in templates use Jinja2 with HTML escaping. Only reviewed repository code should implement Python plugins. Add a fixture test, bump the block version and rebuild. The engine records the definition, analysis file, instance parameters, input identity and rendered fragment digest. Keep stable ids across translations; the initial locale is English. Locale tags and text are stored in block definitions, not a runtime language switch.

## Other workflows

The advanced editor retains the original audience and supplied CSV workflows. Check the disclosure settings before exporting data. A restricted summary must not include observed values or raw records. Advanced previews are HTML only. The v3 builder produces both HTML and PDF.

"""Declarative block discovery, checked data bindings and offline exports."""

import csv
import io
import json
import math
import os
import re
import runpy
from pathlib import Path

import yaml
from jinja2 import Environment, StrictUndefined
from markdown_it import MarkdownIt
from markupsafe import Markup, escape
from common import digest, object_hash

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ENV = Environment(autoescape=True, undefined=StrictUndefined)
ID = re.compile(r"[a-z0-9][a-z0-9_-]{0,79}")
MD = MarkdownIt("commonmark", {"html": False}).disable(["image", "link", "autolink"])
AUDIENCES = ("researcher", "health_institution", "public")


def registry():
    result = {}
    for root, external in [
        (ROOT / "blocks", False),
        (Path(os.getenv("CUSTOM_BLOCKS", ROOT / "custom-blocks")), True),
    ]:
        for path in sorted(root.rglob("*.md")):
            if (
                not path.is_file()
                or path.is_symlink()
                or not path.resolve().is_relative_to(root.resolve())
            ):
                continue
            if path.stat().st_size > 65536:
                raise ValueError(f"Block too large: {path.name}")
            _, header, body = path.read_text(encoding="utf8").split("---", 2)
            spec = yaml.safe_load(header)
            key = spec["id"]
            if not ID.fullmatch(key) or key in result:
                raise ValueError(f"Invalid or duplicate block: {key}")
            spec.setdefault("locale", "en")
            if not isinstance(spec.get("title"), str) or not isinstance(
                spec.get("version"), str
            ):
                raise ValueError("Blocks require a title and a version string")
            params = spec.setdefault("parameters", {})
            if not isinstance(params, dict) or any(
                not ID.fullmatch(k) or not isinstance(v, str) for k, v in params.items()
            ):
                raise ValueError("Block parameters must be named text defaults")
            plugin = path.with_name("analysis.py")
            source = {"template": digest(path)}
            analyse = None
            if not external and path.name == "block.md" and plugin.is_file():
                source["analysis"] = digest(plugin)
                analyse = runpy.run_path(str(plugin))["analyse"]
            if external:
                # Only scalar references. No Jinja expressions, statements or Python from mounts.
                rest = re.sub(r"{{\s*([a-z][a-z0-9_]*)\s*}}", "", body)
                if any(x in rest for x in ("{{", "{%", "{#")):
                    raise ValueError("External blocks accept plain placeholders only")
            spec["category"] = "local" if external else path.relative_to(root).parts[0]
            result[key] = (spec, body, analyse, source)
    return result


def preset(audience):
    if audience not in AUDIENCES:
        raise ValueError("Unknown audience")
    return yaml.safe_load((HERE / "config/presets" / (audience + ".yaml")).read_text())


def catalogue(root):
    return dict(
        blocks=[v[0] for v in registry().values() if v[0].get("context") != "csv"],
        presets={a: preset(a) for a in AUDIENCES},
        topics={
            a: sorted(
                {
                    r["topic"]
                    for r in read_csv(root / a / "data" / "series.csv")
                    if r["measure"] == "cases"
                }
            )
            for a in AUDIENCES
        },
    )


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def table(columns, rows):
    if not columns:
        return Markup("")

    def cell(x):
        return escape("Not available" if x is None else str(x))

    head = "".join(f"<th>{cell(x)}</th>" for x in columns)
    body = "".join(
        "<tr>" + "".join(f"<td>{cell(x)}</td>" for x in row) + "</tr>" for row in rows
    )
    return Markup(
        f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
    )


def chart(plot, style="bar"):
    if not plot:
        return Markup("")
    points = [(str(k), float(v) if v is not None else None) for k, v in plot]
    if style not in ("line", "bar") or any(
        v is not None and not math.isfinite(v) for _, v in points
    ):
        raise ValueError("Choose line or bar and enter finite numbers.")
    scale = max([abs(v) for _, v in points if v is not None] + [1])
    bars = "".join(
        f'<div>{escape(k)} · {escape(v if v is not None else "Missing")}<i style="width:{abs(v or 0) / scale * 95:.2f}%"></i></div>'
        for k, v in points
    )
    return Markup(
        f'<figure data-kind="{style}" data-points="{escape(json.dumps(points))}"><div class="fallback">{bars}</div></figure>'
    )


def series(record):
    parts = []
    for member in record.get("members", [record]):
        years = member["periods"]["requested"]
        values = {r["year"]: r["value"] for r in member["observations"]}
        rows = [(y, values.get(y)) for y in range(years[0], years[1] + 1)]
        s = member["selection"]
        parts.append(
            Markup("<article><h3>{} · {}</h3>{}{}</article>").format(
                s["topic"],
                s["measure"],
                chart(rows, "line"),
                table(["Year", s["measure"]], rows),
            )
        )
    return Markup("").join(parts)


def binding(bundle, e):
    import publish as pub

    name, i = e["block"], e["instance_id"]
    args = (bundle, ROOT, i)
    if name == "reference-comparison":
        return pub.build_block(bundle, bundle.parents[2], ROOT, i, e.get("topic"))
    if name == "series-collection":
        return pub.build_series_collection(
            *args, e["topics"], e["measure"], e.get("years"), e.get("presentation")
        )
    if name == "series-trend":
        return pub.build_series_block(
            *args, e["topic"], e["measure"], e.get("years"), e.get("presentation")
        )
    if name == "monitoring-overview":
        return pub.build_monitoring_block(*args)
    if name == "sensitivity-comparison":
        return pub.build_sensitivity_block(*args)
    if name == "coverage-selection":
        return pub.build_coverage_block(*args)
    return {}


def csv_model(entry, analysis):
    import neutral_display as nd

    kind = entry["block"]
    if "overview" in analysis:
        stats = analysis["category_statistics"]
        cols = [k for k in stats[0] if k != "category_id"] if stats else []
        return dict(
            overview=json.dumps(analysis["overview"]),
            columns=cols,
            rows=[[r[k] for k in cols] for r in stats],
            plot=[
                (f"{h['left']:.3g} to {h['right']:.3g}", h["count"])
                for h in analysis["histogram"]
            ],
        )
    model = dict(
        overview=f"{analysis['row_count']} rows in {analysis['group_count']} groups. {analysis.get('notice', '')}",
        quality=json.dumps(
            dict(missing=analysis["missing"], quality=analysis["quality"])
        ),
    )
    if kind not in nd.CAPABILITIES:
        return model
    d = nd.resolve(kind, entry.get("display"))
    labels = dict(nd.group_labels(analysis))
    rows = []
    plot = []
    stats = d.get("statistics", [])
    cols = (
        ["Group", *stats]
        if stats
        else ["Group", "Period", "Value" if kind == "values-over-time" else "Records"]
    )
    periods = d.get("periods", {})
    for g in analysis["groups"]:
        label = labels.get(g["group"], g["group"])
        if d["groups"] and label not in d["groups"]:
            continue
        if stats:
            s = dict(g["summary"])
            s.update(
                middle50=(s.get("q1"), s.get("q3")),
                range=(s.get("min"), s.get("max")),
                missing=g["n"] - s["n"],
            )
            s.update(q1q3=s["middle50"], minmax=s["range"])
            rows.append([label, *[s.get(k) for k in stats]])
            if "median" in stats:
                plot.append((label, s.get("median")))
        else:
            for obs in g.get("periods", g.get("observation_periods", [])):
                date = obs["period"]
                if periods.get("mode") == "list" and date not in periods["values"]:
                    continue
                if (
                    periods.get("mode") == "range"
                    and not periods["from"] <= date <= periods["to"]
                ):
                    continue
                if kind == "coverage-over-time":
                    rows.append([label, date, 1])
                else:
                    rows.append([label, date, obs.get("value")])
                    plot.append((f"{label} {date}", obs.get("value")))
    if kind == "coverage-over-time":
        from collections import Counter

        counts = Counter((label, date) for label, date, _ in rows)
        rows = [[label, date, n] for (label, date), n in counts.items()]
    if d.get("layout") == "table":
        plot = []
    return dict(model, columns=cols, rows=rows, plot=plot)


def section(spec, body, plugin, ctx, e, title):
    name = e["block"]
    values = dict(ctx["base"])
    params = {**spec["parameters"], **e.get("parameters", {})}
    if set(params) != set(spec["parameters"]) or not all(
        isinstance(v, str) for v in params.values()
    ):
        raise ValueError("Invalid block parameters")
    if spec["category"] == "local":
        # Replace scalar tokens after Markdown parsing, without compiling mounted input.
        html = re.sub(
            r"{{\s*(\w+)\s*}}",
            lambda m: str(escape({**values, **params}[m[1]])),
            MD.render(body),
        )
    else:
        model = plugin(ctx, e) if plugin else {}
        if ctx.get("analysis"):
            model.update(csv_model(e, ctx["analysis"]))
        if name in ("chart", "table"):
            data = list(csv.reader(io.StringIO(params["csv"])))
            if (
                not 2 <= len(data) <= 501
                or not 1 <= len(data[0]) <= 20
                or any(len(row) != len(data[0]) for row in data)
            ):
                raise ValueError("Enter a CSV header and 1–500 equal-width rows")
            model.update(columns=data[0], rows=data[1:])
            if name == "chart":
                if len(data[0]) != 2:
                    raise ValueError("A chart requires two columns")
                model.update(plot=data[1:], style=params["style"])
        values.update(params)
        values.update(model)
        values["table"] = table(model.get("columns"), model.get("rows", []))
        values["chart"] = chart(model.get("plot"), model.get("style", "bar"))
        if name in ("series-trend", "series-collection"):
            values["series"] = series(ctx["record"])
        html = ENV.from_string(MD.render(body)).render(**values)
    return Markup('<section id="{}"><h2>{}</h2>{}</section>').format(
        e["instance_id"], title, Markup(html)
    )


def assemble(bundle, recipe, prov, analysis=None, *, checked=False):
    reg = registry()
    cfg = prov.get("stakeholder", {})
    audience = cfg.get("id", "neutral-overview")
    data = prov.get("data", {})
    snapshot = (
        data.get("snapshot_id")
        or data.get("source_sha256")
        or prov.get("dataset", {}).get("input_sha256")
    )
    if recipe.get("audience") != audience:
        raise ValueError("Audience mismatch")
    if not isinstance(recipe["blocks"], list) or not 1 <= len(recipe["blocks"]) <= 50:
        raise ValueError("Choose 1–50 blocks")
    base = dict(
        question=cfg.get(
            "question", "Descriptive report of the supplied observations."
        ),
        scope="Reported observations in Switzerland and Liechtenstein. Source: FOPH/BAG, Infectious Diseases Dashboard."
        if not analysis
        else "Reader-supplied data. Source authenticity is not independently verified.",
        snapshot=snapshot,
        caution="Notifications are not infections. Testing, reporting practices and revisions affect comparisons. Missing years are not zero. Changes are descriptive, not causal; no confidence intervals are estimated."
        if not analysis
        else "Missing observations are not zero. Descriptive statistics do not establish causal effects.",
    )
    ctx = dict(
        base=base,
        metrics=read_csv(bundle / "metrics.csv") if not analysis else [],
        analysis=analysis,
    )
    existing = {r["instance_id"]: r for r in prov.get("blocks", [])}
    sections = []
    traces = []
    seen = set()
    for e in recipe["blocks"]:
        name = e["block"]
        i = e["instance_id"]
        if not ID.fullmatch(i) or i in seen or name not in reg:
            raise ValueError("Invalid block or duplicate instance")
        seen.add(i)
        spec, body, plugin, source = reg[name]
        if not analysis and spec.get("context") == "csv":
            raise ValueError("CSV block requires a CSV dataset")
        if (
            not checked
            and not analysis
            and set(e)
            - {
                "block",
                "instance_id",
                "parameters",
                "title",
                "topic",
                "topics",
                "measure",
                "years",
                "presentation",
            }
        ):
            raise ValueError("Unknown block field")
        if "years" in e and (
            not isinstance(e["years"], list)
            or len(e["years"]) != 2
            or any(type(t) is not int for t in e["years"])
        ):
            raise ValueError("Enter a start and end year such as 2021-2025")
        if "parameters" in e and not isinstance(e["parameters"], dict):
            raise ValueError("Block parameters must be a mapping")
        if set(e.get("parameters", {})) - set(spec["parameters"]):
            raise ValueError("Unknown block parameter")
        entry = {**spec["parameters"], **e}
        if spec["category"] == "epidemiology":
            for key, value in e.get("parameters", {}).items():
                if key in e and e[key] != value:
                    raise ValueError(f"Conflicting {key}")
                entry[key] = value
        record = existing.get(i) if checked else None
        if record is None:
            record = binding(bundle, entry) if not analysis else {}
        if record and record.get("status") != "verified":
            raise ValueError(record.get("detail", "Block failed validation"))
        if record and not checked:
            prov.setdefault("blocks", []).append(record)
        ctx["record"] = record
        title = recipe.get("titles", {}).get(i) or e.get("title") or spec["title"]
        if not isinstance(title, str) or len(title) > 250:
            raise ValueError("Use a title of up to 250 characters")
        fragment = section(spec, body, plugin, ctx, entry, title)
        sections.append(fragment)
        traces.append(
            dict(
                instance_id=i,
                block=name,
                version=spec["version"],
                locale=spec["locale"],
                title=title,
                configuration=entry,
                inputs=snapshot,
                source=source,
                calculation_sha256=object_hash(
                    {
                        "binding": record
                        or analysis
                        or (ctx["metrics"] if plugin else None),
                        "parameters": entry.get("parameters", {}),
                        "analysis": source.get("analysis"),
                    }
                ),
                output_sha256=object_hash(str(fragment)),
            )
        )
    prov["block_provenance"] = traces
    prov["recipe_sha256"] = object_hash(recipe)
    prov["engine_sha256"] = digest(__file__)
    return sections


def documents(out, fmt, sections, prov, title=None):
    cfg = prov.get("stakeholder", {})
    title = (
        title
        or prov.get("composition", {}).get("effective_title")
        or cfg.get("title")
        or "Supplied data"
    )
    template = ENV.from_string((HERE / "templates/document.html").read_text())
    for doc in ("report", "methods"):
        html = template.render(
            title=title,
            doc=doc,
            fmt=fmt,
            sections=sections,
            prov=prov,
            audience=cfg.get("id", "neutral-overview"),
            layout=(cfg.get("presentation") or {}).get("layout", "technical"),
            library=Markup((HERE / "vendor/echarts.min.js").read_text())
            if fmt == "html" and doc == "report"
            else "",
        )
        target = Path(out) / f"{doc}.{fmt}"
        if fmt == "html":
            target.write_text(html, encoding="utf8")
        else:
            from weasyprint import HTML

            HTML(string=html).write_pdf(target)

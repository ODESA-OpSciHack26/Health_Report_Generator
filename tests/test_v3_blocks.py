"""Actual v3 Markdown block rendering, external definitions and trace identity."""

import json
from pathlib import Path
import pytest

import block_engine as engine
from check_outputs import EMBED

ROOT = Path(__file__).resolve().parents[1]


def render(tmp_path, entries):
    (tmp_path / "metrics.csv").write_text("metric_id,value\nsample,4\n")
    prov = {"stakeholder": {"id": "public"}, "data": {"snapshot_id": "fixture"}}
    sections = engine.assemble(
        tmp_path, {"audience": "public", "blocks": entries}, prov
    )
    return sections, prov


@pytest.fixture
def external(tmp_path, monkeypatch):
    folder = tmp_path / "external"
    folder.mkdir()
    monkeypatch.setenv("CUSTOM_BLOCKS", str(folder))
    path = folder / "block.md"
    path.write_text((ROOT / "custom-blocks/example.md").read_text())
    (folder / "analysis.py").write_text("raise AssertionError('Not trusted')")
    return path


def test_mount_reload_escaping_and_instance_provenance(tmp_path, external):
    entries = [
        dict(
            block="local-note",
            instance_id="one",
            parameters={"note": "<script>alert(1)</script>"},
        ),
        dict(block="local-note", instance_id="two", parameters={"note": "B"}),
    ]
    sections, prov = render(tmp_path, entries)
    assert "&lt;script&gt;" in sections[0] and "<script>" not in sections[0]
    first, second = prov["block_provenance"]
    assert (
        first["source"] == second["source"]
        and first["output_sha256"] != second["output_sha256"]
    )
    assert first["calculation_sha256"] != second["calculation_sha256"]
    assert first["inputs"] == "fixture"
    external.write_text(external.read_text() + "\nChanged.\n")
    new, updated = render(tmp_path, entries)
    assert (
        "Changed." in new[0]
        and updated["block_provenance"][0]["source"] != first["source"]
    )


@pytest.mark.parametrize(
    "bad", ["{{ 1+2 }}", "{% include 'other' %}", "{{ note.upper() }}"]
)
def test_external_blocks_are_data_only(external, bad):
    external.write_text(external.read_text() + bad)
    with pytest.raises(ValueError, match="plain placeholders"):
        engine.registry()


def test_duplicate_id_and_nonfinite_chart_rejected(tmp_path):
    e = dict(block="text", instance_id="one")
    with pytest.raises(ValueError, match="duplicate"):
        render(tmp_path, [e, e])
    with pytest.raises(ValueError, match="finite"):
        render(
            tmp_path,
            [dict(block="chart", instance_id="plot", parameters={"csv": "x,y\nA,NaN"})],
        )


def test_html_and_pdf_use_same_sections(tmp_path):
    entries = [
        dict(block=kind, instance_id=kind) for kind in ("text", "chart", "table")
    ]
    sections, record = render(tmp_path, entries)
    engine.documents(tmp_path, "html", sections, record)
    engine.documents(tmp_path, "pdf", sections, record)
    html = (tmp_path / "report.html").read_text()
    assert json.loads(EMBED.search(html)[1]) == record
    assert (
        html.index('section id="text"')
        < html.index('section id="chart"')
        < html.index('section id="table"')
    )
    assert (tmp_path / "report.pdf").read_bytes().startswith(b"%PDF-")
    assert (tmp_path / "methods.pdf").read_bytes().startswith(b"%PDF-")

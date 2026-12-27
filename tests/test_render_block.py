"""Block emission at render time: saved records only, explicit evidence path, honest failure."""
import json
from pathlib import Path

import publish
from test_composer_contracts import build_bundle

ROOT = Path(__file__).resolve().parents[1]


def block(bundle):
    return publish.build_block(bundle["bundle"], bundle["results"], ROOT)


def test_block_carries_saved_values_and_identities(tmp_path):
    bundle = build_bundle(tmp_path, archive=True)
    record = block(bundle)
    assert record["status"] == "verified"
    assert record["subject"] == "virus"
    assert record["reference_year"] == 2019 and record["latest_year"] == 2025
    assert record["measure"] == "cases"
    assert record["reference_count"] == {"metric_id": "virus:2019:count", "value": "10"}
    assert record["latest_count"] == {"metric_id": "virus:2025:count", "value": "16"}
    assert record["result"]["value"] == 60.0
    assert record["result"]["formula"] == "percent_change"
    assert record["result"]["availability"] == "available"
    assert set(record["identities"]) == {"analytical", "result", "instance"}
    assert record["implementation"]["analysis"]["file"].endswith("analyse.py")
    assert record["lineage"]["source_file"] == "data/virus/data.csv"
    assert record["lineage"]["source_row"] == "2"
    assert record["effective"]["presentation"]["digits"] == 1


def test_block_selection_is_deterministic(tmp_path):
    bundle = build_bundle(tmp_path, archive=True)
    assert block(bundle) == block(bundle)


def test_contract_failure_returns_no_values(tmp_path):
    bundle = build_bundle(tmp_path, archive=True)
    metrics = bundle["bundle"] / "metrics.csv"
    metrics.write_text(metrics.read_text().replace("60.0", "61.0"))
    record = block(bundle)
    assert record["status"] == "failed"
    assert record["code"] == "inconsistent"
    assert "result" not in record and "identities" not in record
    assert any(item["code"] == "digest_disagreement" for item in record["findings"])


def test_render_embeds_checked_evidence_in_both_documents(tmp_path):
    from test_composition import fixture_recipe
    from check_outputs import EMBED
    bundle=build_bundle(tmp_path,archive=True,stakeholder_overrides={"id":"researcher"})
    out=tmp_path/"out"
    publish.render(bundle["bundle"],out/"report.html","html",provenance={"schema":"test"},composition=fixture_recipe(tmp_path))
    sidecar=json.loads((out/"provenance.json").read_text())
    assert sidecar["blocks"][0]["status"]=="verified"
    for document in ["report.html","methods.html"]:
        assert json.loads(EMBED.search((out/document).read_text())[1])==sidecar

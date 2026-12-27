#!/usr/bin/env python3
"""Build one custom stakeholder report, or reuse an identical earlier one."""

import argparse
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import analyse
import inventory
import request_cache as rc
from common import write_json

ROOT = rc.ROOT
STAKEHOLDER_DIR = ROOT / "scripts/health_pipeline/config/stakeholders"


def python_render(request, rid, manifest_path, work_out):
    import cli

    config = Path(work_out).parent / f"{rid}.json"
    write_json(config, {**request, "id": rid})
    cli.prepare(manifest_path, work_out, {rid: config})
    folder = Path(work_out) / "reports" / rid
    import publish

    record = publish.build_provenance(folder / "data", "html", data_root=manifest_path)
    publish.render(
        folder / "data",
        folder / "report.html",
        "html",
        provenance=record,
        provenance_out=folder / "provenance.json",
    )
    return folder


def build_custom(request_path, data_root, out, cache, render=python_render):
    cache, out = Path(cache), Path(out)
    request = analyse.load_config(request_path)
    snap_dir = cache / "snapshot"
    inventory.build(data_root, snap_dir)
    manifest_path = snap_dir / "snapshot.json"
    key, parts = rc.request_key(request_path, manifest_path)

    entry = rc.lookup(cache / "entries", key)
    status = "hit" if entry else "miss"
    if not entry:
        rid = f"custom_{key[:12]}"
        with tempfile.TemporaryDirectory() as tmp:
            report_dir = render(request, rid, manifest_path, Path(tmp) / "results")
            write_json(
                Path(report_dir) / "request_provenance.json",
                {
                    "cache_key": key,
                    "components": parts,
                    "rendered_utc": datetime.now(timezone.utc).isoformat(),
                },
            )
            entry = rc.store(cache / "entries", key, parts, report_dir)

    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(entry, out, ignore=shutil.ignore_patterns(rc.ENTRY))
    return status, key, out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("request")
    ap.add_argument("--out", required=True)
    ap.add_argument("--data-root", default="data/reference")
    ap.add_argument("--cache", default="results/cache/custom_reports")
    a = ap.parse_args()
    status, key, out = build_custom(a.request, a.data_root, a.out, a.cache)
    print(f"cache {status}: key={key} -> {out}")


if __name__ == "__main__":
    try:
        main()
    except ValueError as exc:
        sys.exit(f"Invalid request: {exc}")

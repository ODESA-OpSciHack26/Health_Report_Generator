"""Single entry point for data preparation, reporting and the local editor."""

import argparse
import json
import os
from pathlib import Path
import sys
import yaml
import block_engine as engine
from common import write_json, digest, verify_gate
import publish
import inventory

HERE = engine.HERE
ROOT = engine.ROOT
sys.path.insert(0, str(ROOT / "src"))
PROFILES = {a: HERE / "config/stakeholders" / f"{a}.json" for a in engine.AUDIENCES}


def prepare(data, out, profiles=None):
    import harmonise, checks, analyse

    data, out = Path(data), Path(out)
    if data.is_dir():
        inventory.build(data, out)
        data = out / "snapshot.json"
    inventory.verify(data)
    harmonise.main(["--snapshot", str(data), "--out", str(out)])
    checks.validate(out)
    for a, profile in (profiles or PROFILES).items():
        analyse.analyse(
            out,
            profile,
            HERE / "config/pathogen_class.csv",
            out / "reports" / a / "data",
        )


def render(root, data, recipe, dest, formats=("html", "pdf")):
    a = recipe["audience"]
    if a not in PROFILES:
        raise ValueError("Unknown audience")
    bundle = Path(root) / a / "data"
    dest.mkdir(exist_ok=True, parents=True)
    publish.publish_evidence(bundle, dest / "data")
    write_json(dest / "recipe.json", recipe)
    sections = None
    for fmt in formats:
        prov = publish.build_provenance(
            bundle,
            fmt,
            data_root=data,
            workflow_config=publish._workflow_record(ROOT / "workflow/config.yaml"),
        )
        if formats == ("html",):
            prov["preview"] = {
                "notice": "Preview only. Not reviewed or published.",
                "accepted_output": False,
            }
        if sections is None:
            sections = engine.assemble(bundle, recipe, prov)
            trace = prov["block_provenance"]
            identity = prov["code"]["source_identity"]
            records = prov.get("blocks", [])
            recipe_digest = prov["recipe_sha256"]
        else:
            if prov["code"]["source_identity"]["content"] != identity["content"]:
                raise ValueError("Source changed during export")
            prov.update(
                block_provenance=trace,
                blocks=records,
                recipe_sha256=recipe_digest,
                engine_sha256=digest(engine.__file__),
            )
        engine.documents(dest, fmt, sections, prov)
        publish.source_identity.assert_unchanged(identity, ROOT)
        write_json(
            dest / ("provenance.json" if fmt == "html" else "provenance.pdf.json"), prov
        )
    publish.validate_published_evidence(dest)


def artifacts(out, audiences):
    result = {}
    for a in audiences:
        folder = out / "reports" / a
        manifest = publish.verify_bundle(folder / "data")
        names = [
            "recipe.json",
            "report.html",
            "report.pdf",
            "methods.html",
            "methods.pdf",
            "provenance.json",
            "provenance.pdf.json",
            "data/bundle.json",
        ]
        names.extend("data/" + n for n in manifest["files"])
        for n in names:
            f = folder / n
            result[f.relative_to(out).as_posix()] = digest(f)
    return result


def verify(out):
    import check_outputs, verify_release

    release = json.loads((out / "release.json").read_text())
    audiences = release["audiences"]
    if not audiences or not set(audiences) <= set(PROFILES):
        raise ValueError("Invalid release audiences")
    if artifacts(out, audiences) != release["files"]:
        raise ValueError("Release artifact hash mismatch")
    verify_gate(out)
    _, snap = inventory.verify(out / "snapshot.json")
    for a in audiences:
        folder = out / "reports" / a
        publish.validate_published_evidence(folder)
        errors = verify_release.check_provenance(folder) + verify_release.check_links(
            folder
        )
        if errors:
            raise ValueError("; ".join(errors))
        record = json.loads((folder / "provenance.json").read_text())
        if (
            record["data"]["snapshot_id"] != snap["snapshot_id"]
            or record["stakeholder"]["id"] != a
        ):
            raise ValueError("Snapshot or audience mismatch")
        from common import object_hash

        if record["recipe_sha256"] != object_hash(
            json.loads((folder / "recipe.json").read_text())
        ):
            raise ValueError("Recipe identity differs from report")
        pdf_record = json.loads((folder / "provenance.pdf.json").read_text())
        if pdf_record["block_provenance"] != record["block_provenance"]:
            raise ValueError("HTML and PDF blocks differ")
        for doc in ("report", "methods"):
            embedded = check_outputs.EMBED.findall((folder / f"{doc}.html").read_text())
            if len(embedded) != 1 or json.loads(embedded[0]) != record:
                raise ValueError("Embedded provenance mismatch")
            if not (folder / f"{doc}.pdf").read_bytes().startswith(b"%PDF-"):
                raise ValueError("Invalid PDF")
    print(f"Verified {len(release['files'])} artifacts for {len(audiences)} audiences")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "action",
        choices=["generate", "verify", "serve", "sync", "prepare"],
        nargs="?",
        default="serve",
    )
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--all", action="store_true")
    choice.add_argument("--recipe", type=Path)
    parser.add_argument(
        "--out", type=Path, default=os.getenv("REPORT_OUTPUT", "results")
    )
    parser.add_argument(
        "--data-root", type=Path, default=os.getenv("REPORT_DATA", "data/reference")
    )
    args = parser.parse_args()
    out = args.out.resolve()
    data = args.data_root.resolve()
    if args.action == "verify":
        return verify(out)
    if args.action == "sync":
        os.environ["HEALTH_SYNC_ROOT"] = str(out / "synced")
        import sync_idd_exports

        return sync_idd_exports.main()
    if args.action == "serve":
        import composer_site

        out = out / "workbench"
        prepare(data, out)
        return composer_site.main(
            [
                "--work-root",
                str(out / "sessions"),
                "--inputs-root",
                str(out / "reports"),
                "--data-root",
                str(out),
                "--port",
                "8080",
            ]
        )
    recipes = (
        [yaml.safe_load(args.recipe.read_text())]
        if args.recipe
        else [engine.preset(a) for a in PROFILES]
    )
    audiences = [r["audience"] for r in recipes]
    prepare(data, out, {a: PROFILES[a] for a in audiences})
    if args.action == "prepare":
        return
    for r in recipes:
        print("Rendering", r["audience"], flush=True)
        render(out / "reports", data, r, out / "reports" / r["audience"])
    import release

    release.build_release(out, audiences=audiences, files=artifacts(out, audiences))
    verify(out)


if __name__ == "__main__":
    main()

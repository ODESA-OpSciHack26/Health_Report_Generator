"""Report-container configuration must remain aligned and exercised in CI."""
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_report_image_matches_toolchain_contract():
    contract = json.loads((ROOT / "workflow/toolchain.json").read_text())
    dockerfile = (ROOT / "Dockerfile.report").read_text()

    assert contract["limit_bytes"]==1_500_000_000
    assert "USER 10001:10001" in dockerfile
    assert "requirements.lock.txt" in dockerfile
    for retired in ("rocker/", "renv", "marimo", "quarto", "snakemake", "tinytex"):
        assert retired not in dockerfile.lower()


def test_service_uses_private_volumes_and_loopback():
    report=yaml.safe_load((ROOT/"compose.yaml").read_text())["services"]["report"]
    assert report["read_only"] and report["cap_drop"]==["ALL"]
    assert report["ports"]==["127.0.0.1:8080:8080"]
    assert "results:/results" in report["volumes"]
    assert not report.get("privileged")


def test_container_gate():
    workflow=(ROOT/".github/workflows/validate.yml").read_text()
    for requirement in ["rootless","1500000000","--network none","--read-only","generate --all","docker image inspect"]:
        assert requirement in workflow


def test_native_desktop_bundles():
    report = yaml.safe_load((ROOT / "compose.yaml").read_text())["services"]["report"]
    assert "platform" not in report
    assert "healthcheck" in report
    jobs = yaml.safe_load((ROOT / ".github/workflows/validate.yml").read_text())["jobs"]
    matrix = jobs["container"]["strategy"]["matrix"]["include"]
    assert {entry["arch"] for entry in matrix} == {"amd64", "arm64"}
    assert {os.split("-")[0] for os in jobs["desktop"]["strategy"]["matrix"]["os"]} == {
        "windows", "macos", "ubuntu"
    }
    for name in ("start.sh", "start.ps1"):
        launcher = (ROOT / name).read_text()
        assert "--no-build --pull never --wait" in launcher
        assert "http://127.0.0.1:8080/" in launcher

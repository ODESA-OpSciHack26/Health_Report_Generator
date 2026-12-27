import json
from pathlib import Path

import tomllib

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = json.loads((ROOT / "workflow/toolchain.json").read_text())
WORKFLOWS = (
    ".github/workflows/validate.yml",
    ".github/workflows/refresh-idd-data.yml",
)


def text(path: str) -> str:
    return (ROOT / path).read_text()


def test_python_contract_is_aligned():
    assert "python:"+CONTRACT["python"]+"-slim" in text("Dockerfile.report")
    assert CONTRACT["lock"] in text("Dockerfile.report")
    assert not (ROOT/"renv.lock").exists()


def test_canonical_data_root_is_used_everywhere_active():
    config = text("workflow/config.yaml")
    assert "data_root: data/reference" in config
    for workflow in WORKFLOWS:
        content = text(workflow)
        assert "data_root=Data" not in content
    migration = json.loads(text("docs/phase-3-data-migration.json"))
    assert migration["canonical_root"] == "data/reference"
    assert migration["legacy_root"] == "Data"
    assert migration["unmapped_legacy_directories"] == 0
    assert len(migration["entries"]) == migration["legacy_dataset_directories"] == 37


def test_legacy_data_root_remains_removed_and_auditable():
    assert not (ROOT / "Data").exists()
    migration = json.loads(text("docs/phase-3-data-migration.json"))
    removal = json.loads(text("docs/phase-4-legacy-removal.json"))
    assert removal["action"] == "remove_frozen_legacy_data_root"
    assert removal["canonical_root"] == migration["canonical_root"] == "data/reference"
    assert removal["legacy_root"] == migration["legacy_root"] == "Data"
    assert removal["legacy_snapshot_id"] == migration["legacy_snapshot_id"]
    assert removal["canonical_snapshot_id"] == migration["canonical_snapshot_id"]
    assert removal["legacy_dataset_directories"] == migration["legacy_dataset_directories"] == 37
    assert removal["legacy_files_removed"] == 74
    assert removal["unmapped_legacy_directories"] == 0


def test_project_metadata_does_not_define_a_second_runtime_resolution():
    project = tomllib.loads(text("pyproject.toml"))
    assert project["project"]["requires-python"] == ">=3.11.6,<3.12"
    assert project["project"]["dependencies"] == []
    assert (ROOT / "scripts/health_pipeline/requirements.lock.txt").is_file()

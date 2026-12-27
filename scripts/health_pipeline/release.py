"""Record artifacts, exact code/config hashes, and the actual build environment.

Source identity is resolved through the shared ``source_identity`` module: an explicitly
supplied record is verified against the declared execution inputs and any defect fails
the release instead of downgrading to "unknown". Git fields keep their observed-at-runtime
meaning; the host-reported revision appears only in the additive ``source_identity`` block.
"""

import platform
from pathlib import Path

import source_identity
from common import write_json


def build_release(out, source_identity_path=None, *, audiences=None, files=None):
    project = Path(__file__).resolve().parents[2] if audiences else Path.cwd()
    identity = source_identity.resolve(project, source_identity_path)
    record = {
        "schema": "health-report/release/3",
        "git_commit": source_identity.observe_commit(project),
        "source_identity": identity,
        "python": platform.python_version(),
        "audiences": list(audiences or []),
        "files": files or {},
    }
    source_identity.assert_unchanged(identity, project)
    write_json(Path(out) / "release.json", record)
    return record

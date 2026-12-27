"""Check unchanged reference data against release/v2.0.0-rc.1 (8694447)."""

import hashlib
import json
from pathlib import Path
import sys

BASELINE = "d0709708a8057815801497701bfaa145017979f1ecace4508ae46237438573ee"
EXPECTED = {
    "metrics.csv": "e4e37ba8162c5c911b30741f065e37a62c4f7dbf6970e2e4deb51a11d862555f",
    "series.csv": "8ed503bee5bc41a60200456c9263c6d7f22f8d1d507d6520daac4b88635a611a",
}
out = Path(sys.argv[1])
if json.loads((out / "snapshot.json").read_text())["snapshot_id"] != BASELINE:
    print("Snapshot differs from 8694447; byte comparison does not apply.")
else:
    for audience in ("researcher", "health_institution", "public"):
        for name, expected in EXPECTED.items():
            data = (out / "reports" / audience / "data" / name).read_bytes()
            if hashlib.sha256(data).hexdigest() != expected:
                raise SystemExit(f"Baseline mismatch: {audience}/{name}")
    print("All six annotated series and metrics files match v2.")

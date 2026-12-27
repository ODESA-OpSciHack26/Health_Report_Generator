"""A second identical request must reuse the first report; any change must not."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/health_pipeline"))

import custom_report as cr  # noqa: E402

PUBLIC = ROOT / "scripts/health_pipeline/config/stakeholders/public.json"


@pytest.fixture
def setup(tmp_path):
    raw = tmp_path / "raw" / "X_oblig"
    raw.mkdir(parents=True)
    (raw / "data.csv").write_text("a,b\n1,2\n")
    request = json.loads(PUBLIC.read_text())
    path = tmp_path / "req.json"
    path.write_text(json.dumps(request))
    calls = []

    def render(req, rid, manifest, work_out):
        calls.append(rid)
        d = Path(work_out) / "reports" / rid
        d.mkdir(parents=True)
        (d / "report.html").write_text("<html>report</html>")
        (d / "provenance.json").write_text('{"rendered": "now"}')
        return d

    return tmp_path, path, calls, render


def run(tmp_path, path, render, name="out"):
    return cr.build_custom(path, tmp_path / "raw", tmp_path / name, tmp_path / "cache", render)


def test_miss_then_hit_renders_once(setup):
    tmp_path, path, calls, render = setup
    status1, key1, out1 = run(tmp_path, path, render, "out1")
    status2, key2, out2 = run(tmp_path, path, render, "out2")
    assert (status1, status2) == ("miss", "hit")
    assert key1 == key2 and len(calls) == 1
    assert (out2 / "report.html").read_text() == "<html>report</html>"
    assert json.loads((out2 / "request_provenance.json").read_text())["cache_key"] == key1


def test_changed_request_renders_again(setup):
    tmp_path, path, calls, render = setup
    run(tmp_path, path, render, "out1")
    request = json.loads(path.read_text())
    request["years"] = [2022, 2025]
    path.write_text(json.dumps(request))
    status, _, _ = run(tmp_path, path, render, "out2")
    assert status == "miss" and len(calls) == 2


def test_invalid_request_renders_nothing(setup):
    tmp_path, path, calls, render = setup
    request = json.loads(path.read_text())
    request["geography"] = "ZH"
    path.write_text(json.dumps(request))
    with pytest.raises(ValueError):
        run(tmp_path, path, render)
    assert calls == []


@pytest.mark.parametrize("fails",[False,True])
def test_isolated_custom_profile(tmp_path,monkeypatch,fails):
    import cli
    import publish
    def prepare(manifest,out,profiles):
        path=profiles["custom_abc123"]
        assert tmp_path in path.parents
        assert json.loads(path.read_text())["id"]=="custom_abc123"
        if fails:raise RuntimeError("failed")
    monkeypatch.setattr(cli,"prepare",prepare)
    monkeypatch.setattr(publish,"build_provenance",lambda *a,**k:{})
    monkeypatch.setattr(publish,"render",lambda *a,**k:None)
    args=({"years":[2022,2025]},"custom_abc123",tmp_path/"m.json",tmp_path/"results")
    if fails:
        with pytest.raises(RuntimeError):cr.python_render(*args)
    else:assert cr.python_render(*args).name=="custom_abc123"

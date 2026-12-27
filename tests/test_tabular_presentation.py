"""Exercise the offline HTML presentation on the shipped table."""
from pathlib import Path
import json
import tabular_run

def test_html_profiles_and_chart_data(tmp_path):
    base=Path(__file__).resolve().parents[1]/"examples/tabular"
    out=tmp_path/"example"
    tabular_run.run_tabular(base/"observations.csv",base/"request.json",out)
    for audience,layout in [("public","editorial"),("researcher","technical"),("health_institution","dashboard")]:
        report=out/audience/"report.html"
        html=report.read_text()
        assert f'class="{layout}"' in html
        assert "data-points=" in html and '<script src="http' not in html
        assert 'href="methods.html"' in html
        assert json.loads((report.parent/"provenance.json").read_text())["block_provenance"]

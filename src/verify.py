"""Run pytest and record actual machine-readable evidence for the quality page."""

import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from src.config import ROOT, REPORTS


def run():
    REPORTS.mkdir(exist_ok=True)
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "--junitxml=reports/pytest.xml"],
        cwd=ROOT,
        text=True,
        capture_output=True,
    )
    print(result.stdout, end="")
    print(result.stderr, end="", file=sys.stderr)
    (REPORTS / "pytest_output.txt").write_text(result.stdout + result.stderr)
    suites = ET.parse(REPORTS / "pytest.xml").getroot()
    totals = {
        key: sum(int(s.attrib.get(key, 0)) for s in suites.iter("testsuite"))
        for key in ["tests", "failures", "errors", "skipped"]
    }
    totals.update(
        return_code=result.returncode,
        ran_at_utc=datetime.now(timezone.utc).isoformat(),
        command="python -m pytest -q --junitxml=reports/pytest.xml",
        python=sys.version.split()[0],
    )
    totals["passed"] = (
        totals["tests"] - totals["failures"] - totals["errors"] - totals["skipped"]
    )
    (REPORTS / "test_results.json").write_text(json.dumps(totals, indent=2))
    return result.returncode


if __name__ == "__main__":
    sys.exit(run())

from __future__ import annotations

# Standard library imports
import os
import subprocess
import sys

# First-party imports
from tests.harness.efficiency.helpers import repo_root


class TestEfficiencyReports:
    def test_every_report_of_the_repository_is_valid_and_every_done_phase_has_one(self) -> None:
        result = subprocess.run(
            [sys.executable, str(repo_root() / ".claude" / "scripts" / "reports" / "efficiency.py"), "check"],
            cwd=repo_root(),
            check=False,
            capture_output=True,
            text=True,
            env={**os.environ, "HS_CLOSED_ISSUES": ""},
            timeout=120,
        )
        assert result.stdout == "", result.stdout
        assert result.returncode == 0, result.stderr

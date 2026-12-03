from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.verification.checks.check_runner import CheckRunner

RESULT_KEYS = ["name", "command", "exit_code", "evidence", "status", "reason"]


def load_check_runs() -> CheckRunner:
    """Return the runner of the required checks."""
    return CheckRunner()


def a_check(name: str, command: str) -> Dict[str, str]:
    """Return one required check of the work contract."""
    return {"name": name, "command": command}


def run(checks: List[Dict[str, str]], tmp_path: Path, timeout_s: int = 30) -> List[JsonTypes.Object]:
    """Run the checks in ``tmp_path`` and return their results."""
    return load_check_runs().run_checks(tmp_path, checks, tmp_path / "evidence", timeout_s)

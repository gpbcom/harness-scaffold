from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / ".claude" / "scripts"


def call(expression: str, setup: str = "", env: Optional[Dict[str, str]] = None) -> JsonTypes.Value:
    """Evaluate an expression in a child process, with the parts of the checks as ``tools``, and return its JSON value.

    ``env`` is added to the child's environment, such as a ``TMPDIR`` that the checks must leave untouched.
    """
    code = (
        f"import sys, json; sys.path.insert(0, {str(SCRIPTS)!r}); from pathlib import Path\n"
        "from bootstrap_harness.checks.check_tools import CheckTools\ntools = CheckTools()\n"
        f"{setup}\nprint(json.dumps({expression}))"
    )
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True, env={**os.environ, **(env or {})}
    )
    return json.loads(result.stdout.splitlines()[-1])

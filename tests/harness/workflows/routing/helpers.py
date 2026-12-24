from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import RUN, js_constant, js_function

ROUTING_TASKS: List[Dict[str, JsonValue]] = [
    {
        "id": "K01",
        "agent": "test-writer",
        "wave": 1,
        "files": ["tests/harness/x/test_a.py", "tests/harness/x/{test_b,test_c}.py"],
    },
    {
        "id": "K02",
        "agent": "implementer",
        "wave": 2,
        "files": [".claude/scripts/bootstrap_harness/x/", "pyproject.toml", "uv.lock"],
    },
    {
        "id": "K03",
        "agent": "implementer",
        "wave": 2,
        "files": [".claude/scripts/bootstrap_harness/y/**/*.py"],
    },
    {"id": "K04", "agent": "doc-writer", "wave": 3, "files": ["docs/technical/x.md"]},
]
ROUTING_FUNCTIONS: List[str] = [
    "normalise",
    "agentFor",
    "pathsOf",
    "docOwnerOf",
    "namesAFile",
    "pythonFileOf",
    "ownersOf",
    "detailPathsOf",
    "expandBraces",
    "globCovers",
    "planFilesIn",
    "routeBlocker",
    "isTestPath",
    "ownedTestsIn",
]
ROUTING_CONSTANTS: List[str] = ["ROOTS", "WORKER_TREE", "DOC_OWNERS", "notInRepository"]


def run_js(
    tmp_path: Path,
    names: List[str],
    constants: List[str],
    tasks: List[Dict[str, JsonValue]],
    expression: str,
) -> JsonValue:
    """Run ``expression`` under node with the named functions and constants of the run workflow, and parse its JSON."""
    parts = [js_constant(RUN, name) for name in constants]
    parts += [js_function(RUN, name) for name in names]
    script = "\n".join(
        [
            *parts,
            f"const tasks = {json.dumps(tasks)}",
            "function log() {}",
            "function note() {}",
            f"process.stdout.write(JSON.stringify({expression}))",
        ]
    )
    path = tmp_path / "routing.js"
    path.write_text(script, encoding="utf-8")
    result = subprocess.run(["node", str(path)], capture_output=True, text=True, check=True, timeout=60)
    parsed: JsonValue = json.loads(result.stdout)
    return parsed

"""Sample scripts and a sample scenario for the tests of the script player.

The scripts are written as text into a temporary folder, so that no script is ever a module of ``tests/``.
"""

from __future__ import annotations

import json
import textwrap
from pathlib import Path
from typing import Dict, List

from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.module.qa.contract.contract import FleetContract


def a_scenario() -> QaScenario:
    """Give the example scenario of the contract, with two fixtures and a clock."""
    data = FleetContract(ContractName.SCENARIO).example().model_dump(mode="json", exclude_unset=True)
    data["fixtures"] = ["company-small", "work-order-closed"]
    return QaScenario.model_validate(data)


def a_script(folder: Path, body: str) -> Path:
    """Write ``body`` as the script of the scenario, and give its path."""
    script = folder / "scripts" / "test_sc_0042.py"
    script.parent.mkdir(parents=True, exist_ok=True)
    script.write_text(textwrap.dedent(body), encoding="utf-8")
    return script


def a_sample_script(folder: Path, scenario: str) -> Path:
    """Write the sample script, which fails at ``then`` line 0 until ``fix_the_bug`` is called.

    It writes what it sees of its environment to ``environment.json`` in the evidence folder.
    """
    body = f"""
        import json
        import os
        import sys
        from pathlib import Path

        fixed = (Path(__file__).resolve().parent / "fixed").exists()
        seen = {{
            "variables": {{name: value for name, value in os.environ.items() if name.startswith("HSCAFFOLD_QA_")}},
            "names": sorted(os.environ),
            "cwd": os.getcwd(),
        }}
        evidence = Path(os.environ["HSCAFFOLD_QA_EVIDENCE"]) / "environment.json"
        evidence.write_text(json.dumps(seen), encoding="utf-8")
        attempt = {{
            "scenario": {scenario!r},
            "passed": fixed,
            "failed-then": None if fixed else 0,
            "outcome": "line refused" if fixed else "line accepted",
            "evidence": ["environment.json"],
        }}
        print("Playing the scenario.")
        print(json.dumps(attempt))
        print()
        sys.exit(0 if fixed else 1)
    """
    return a_script(folder, body)


def a_silent_script(folder: Path) -> Path:
    """Write a script that prints nothing."""
    return a_script(folder, "import sys\nsys.exit(0)\n")


def a_printing_script(folder: Path, lines: List[str]) -> Path:
    """Write a script that prints ``lines`` and ends."""
    return a_script(folder, f"for line in {lines!r}:\n    print(line)\n")


def a_sleeping_script(folder: Path) -> Path:
    """Write a script that appends to the file of ``heartbeat_of`` while it lives, for at most 30 seconds."""
    body = """
        import time
        from pathlib import Path

        heartbeat = Path(__file__).resolve().parent / "heartbeat"
        for _ in range(600):
            with heartbeat.open("a", encoding="utf-8") as stream:
                stream.write(".")
            time.sleep(0.05)
    """
    return a_script(folder, body)


def heartbeat_of(script: Path) -> Path:
    """Give the file a sleeping script appends to."""
    return script.parent / "heartbeat"


def fix_the_bug(script: Path) -> None:
    """Make the sample script pass from now on."""
    (script.parent / "fixed").write_text("fixed\n", encoding="utf-8")


def variables_seen(evidence: Path) -> Dict[str, str]:
    """Give the ``HSCAFFOLD_QA_`` variables the sample script saw, from its evidence folder."""
    return json.loads((evidence / "environment.json").read_text(encoding="utf-8"))["variables"]


def names_seen(evidence: Path) -> List[str]:
    """Give the names of every variable the sample script saw, from its evidence folder."""
    return json.loads((evidence / "environment.json").read_text(encoding="utf-8"))["names"]


def folder_seen(evidence: Path) -> str:
    """Give the working folder of the sample script, from its evidence folder."""
    return json.loads((evidence / "environment.json").read_text(encoding="utf-8"))["cwd"]

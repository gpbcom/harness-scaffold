from __future__ import annotations

# Standard library imports
import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes

ROOT = Path(__file__).resolve().parents[4]
SCRIPT = ROOT / ".claude" / "scripts" / "contracts" / "work_contract.py"
NOW = "2027-02-16T09:00:00Z"
LATER = "2027-02-16T10:00:00Z"
APPROVAL_LABEL = "needs-maintainer-approval"


def run(cwd: Path, command: str, *args: str, now: Optional[str] = NOW) -> subprocess.CompletedProcess[str]:
    """Run ``work_contract.py <command> <args> --now <now>`` in ``cwd``."""
    arguments: List[str] = [sys.executable, str(SCRIPT), command, *args]
    if now is not None:
        arguments += ["--now", now]
    return subprocess.run(arguments, cwd=cwd, capture_output=True, text=True, check=False, timeout=60)


def write_json(path: Path, value: JsonTypes.Value) -> Path:
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    return path


def read_json(path: Path) -> JsonTypes.Object:
    loaded = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded


def a_task(task_id: str, agent: str, files: List[str], depends_on: Optional[List[str]] = None) -> JsonTypes.Object:
    return {
        "id": task_id,
        "title": f"Task {task_id}",
        "agent": agent,
        "depends_on": depends_on or [],
        "files": files,
        "done_when": f"pytest {task_id}",
    }


def a_graph() -> List[JsonTypes.Object]:
    return [
        a_task("K01", "test-writer", ["tests/test_report.py"]),
        a_task("K02", "implementer", ["src/report.py"], ["K01"]),
    ]


def a_ticket(labels: Optional[List[str]] = None) -> JsonTypes.Object:
    return {
        "id": "T9.01",
        "kind": "feature",
        "labels": labels or [],
        "acceptance_criteria": [
            {
                "id": "AC1",
                "text": "The report lists every order.",
                "check": "pytest tests/test_report.py",
                "tasks": ["K01", "K02"],
            }
        ],
        "shared_contracts": [],
    }


def a_study_note() -> Dict[str, List[str]]:
    return {"pages": ["docs/specs/f1.md"], "files": ["src/report.py"]}


def ticket_state(labels: Optional[List[str]] = None, status: str = "Ready") -> JsonTypes.Object:
    return {"labels": labels or [], "status": status}


def a_decision(version: int = 1, **overrides: JsonTypes.Value) -> JsonTypes.Object:
    decision: JsonTypes.Object = {
        "action": "approve",
        "actor": "maintainer-jo",
        "actor_is_maintainer": True,
        "actor_is_agent": False,
        "version": version,
        "comment": "",
        "subject": "",
        "ticket_labels": [],
        "ticket_status": "Ready",
    }
    decision.update(overrides)
    return decision


def build_args(cwd: Path, graph: Path, out: Path, roles: Optional[Path] = None) -> List[str]:
    ticket = write_json(cwd / "ticket.json", a_ticket())
    note = write_json(cwd / "note.json", a_study_note())
    arguments = [
        "--graph",
        str(graph),
        "--ticket",
        str(ticket),
        "--study-note",
        str(note),
        "--starting-commit",
        "abc1234def",
        "--owner",
        "architect-bot",
        "--out",
        str(out),
    ]
    if roles is not None:
        arguments += ["--roles", str(roles)]
    return arguments


def built_contract(cwd: Path) -> Path:
    graph = write_json(cwd / "graph.json", a_graph())
    out = cwd / "contract.json"
    result = run(cwd, "build", *build_args(cwd, graph, out))
    assert result.returncode == 0, result.stderr
    return out


def proposed_contract(cwd: Path) -> Path:
    contract = built_contract(cwd)
    result = run(cwd, "propose", "--contract", str(contract))
    assert result.returncode == 0, result.stderr
    return contract


def approved_contract(cwd: Path) -> Path:
    contract = proposed_contract(cwd)
    decision = write_json(cwd / "decision.json", a_decision())
    result = run(cwd, "decide", "--contract", str(contract), "--decision", str(decision), now=LATER)
    assert result.returncode == 0, result.stderr
    return contract

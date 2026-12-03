from __future__ import annotations

# Standard library imports
import json
import subprocess
from copy import deepcopy
from functools import cache
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from bootstrap_harness.contracts.contract_lifecycle import ContractLifecycle
from bootstrap_harness.team.contract_facts import ContractFacts

NOW = "2026-11-28T10:00:00Z"
LATER = "2026-11-29T10:00:00Z"
MAINTAINER = "maintainer-1"
ROOT = Path(__file__).resolve().parents[3]

ROLES: Dict[str, str] = {
    "K01": "Test Engineer",
    "K02": "Backend Engineer",
    "K03": "Frontend Engineer",
}
FILES: Dict[str, str] = {
    "K01": "tests/a.py",
    "K02": "backend/a.py",
    "K03": "frontend/a.ts",
}


def lifecycle() -> ContractLifecycle:
    return ContractLifecycle()


@cache
def facts() -> ContractFacts:
    return ContractFacts()


def git(top: Path, *arguments: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(top), *arguments], check=True, capture_output=True, text=True, encoding="utf-8"
    )
    return done.stdout.strip()


def a_repository(top: Path) -> str:
    top.mkdir(parents=True, exist_ok=True)
    git(top, "init", "-q", "-b", "develop")
    git(top, "config", "user.email", "agent@example.com")
    git(top, "config", "user.name", "Agent")
    git(top, "config", "commit.gpgsign", "false")
    (top / "README.md").write_text("start\n", encoding="utf-8")
    git(top, "add", "README.md")
    git(top, "commit", "-q", "-m", "start")
    return git(top, "rev-parse", "HEAD")


def a_draft(starting_commit: str) -> Dict[str, JsonValue]:
    tasks: List[JsonValue] = [
        {
            "id": task_id,
            "title": f"Task {task_id}",
            "role": role,
            "depends_on": [] if task_id == "K01" else ["K01"],
            "files": [FILES[task_id]],
            "check": "pytest tests/a",
            "failing_test": task_id == "K01",
        }
        for task_id, role in ROLES.items()
    ]
    return {
        "ticket": "T9.01",
        "kind": "feature",
        "study_note": {"pages": ["docs/specs/f25.md"], "files": ["backend/a.py"]},
        "starting_commit": starting_commit,
        "base_branch": "develop",
        "acceptance_criteria": [
            {"id": "C1", "text": "A works.", "check": "pytest tests/a", "tasks": ["K01", "K02", "K03"]}
        ],
        "shared_contracts": [],
        "file_ownership": {
            "Test Engineer": ["tests/a.py"],
            "Backend Engineer": ["backend/a.py"],
            "Frontend Engineer": ["frontend/a.ts"],
            "Code Reviewer": [],
        },
        "tasks": tasks,
        "required_checks": ["pytest", "ruff check ."],
        "handoff_evidence": ["commits", "changed files", "checks with exit codes", "blockers"],
        "flags": [],
        "version": 1,
        "state": "Draft",
        "proposed_on": None,
        "approval": None,
        "owner": "architect-1",
        "history": [],
        "audit": [],
    }


def a_decision() -> Dict[str, JsonValue]:
    return {
        "action": "approve",
        "actor": MAINTAINER,
        "actor_is_maintainer": True,
        "actor_is_agent": False,
        "version": 1,
        "comment": "Looks right.",
        "subject": "",
        "ticket_labels": [],
        "ticket_status": "Ready",
    }


def approved(draft: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
    module = lifecycle()
    proposed = module.propose(deepcopy(draft), NOW)
    result = module.decide(proposed, a_decision(), LATER)
    assert result["result"] == "applied"
    contract = result["contract"]
    assert isinstance(contract, dict)
    return contract


def write(top: Path, contract: Dict[str, JsonValue], name: str = "contract.json") -> Path:
    path = top / name
    path.write_text(json.dumps(contract, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def an_approved_file(top: Path, starting_commit: str, required_checks: Optional[JsonValue] = None) -> Path:
    contract = approved(a_draft(starting_commit))
    if required_checks is not None:
        contract["required_checks"] = required_checks
        approval = contract["approval"]
        assert isinstance(approval, dict)
        approval["digest"] = lifecycle().digest(contract)
    return write(top, contract)

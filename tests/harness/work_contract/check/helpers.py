from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from bootstrap_harness.contracts.contract_checker import ContractChecker

ARCHITECT = "Architect"
BACKEND = "Backend Engineer"
FRONTEND = "Frontend Engineer"
TESTER = "Test Engineer"
REVIEWER = "Code Reviewer"
RELEASER = "Release Engineer"
ROLES = [ARCHITECT, BACKEND, FRONTEND, TESTER, REVIEWER, RELEASER]
EVIDENCE = ["commits", "changed files", "checks with exit codes", "blockers"]
ACCEPTED = {"by": "person", "reason": "Known.", "on": "2026-11-28"}


def run_check(contract: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
    """Run the contract check on a contract."""
    return ContractChecker().check(contract)


def a_task(
    task_id: str,
    role: str,
    files: List[str],
    depends_on: Optional[List[str]] = None,
    failing_test: bool = False,
) -> Dict[str, JsonValue]:
    """Build one task of a contract."""
    return {
        "id": task_id,
        "title": f"Task {task_id}",
        "role": role,
        "depends_on": depends_on or [],
        "files": files,
        "check": "uv run pytest",
        "failing_test": failing_test,
    }


def a_flag(code: str, subject: str, accepted: Optional[Dict[str, str]] = None) -> Dict[str, JsonValue]:
    """Build one existing flag of a contract."""
    return {
        "kind": "overlap" if code == "overlap" else "gap",
        "code": code,
        "subject": subject,
        "roles": [],
        "message": f"{code} on {subject}",
        "accepted": accepted,
    }


def a_contract(kind: str = "feature") -> Dict[str, JsonValue]:
    """Build a valid contract with no flag: a test task first, then its implementation."""
    return {
        "ticket": "T1.07",
        "kind": kind,
        "study_note": {"pages": ["docs/specs/a.md"], "files": ["src/a.py"]},
        "starting_commit": "abc1234",
        "base_branch": "develop",
        "acceptance_criteria": [
            {"id": "AC1", "text": "It works.", "check": "uv run pytest", "tasks": ["K01", "K02"]},
        ],
        "shared_contracts": [],
        "file_ownership": {TESTER: ["tests/test_a.py"], BACKEND: ["src/a.py"]},
        "tasks": [
            a_task("K01", TESTER, ["tests/test_a.py"], failing_test=True),
            a_task("K02", BACKEND, ["src/a.py"], depends_on=["K01"]),
        ],
        "required_checks": ["uv run pytest"],
        "handoff_evidence": list(EVIDENCE),
        "flags": [],
        "version": 1,
        "state": "Draft",
        "proposed_on": None,
        "approval": None,
        "owner": "person",
        "history": [],
        "audit": [],
    }

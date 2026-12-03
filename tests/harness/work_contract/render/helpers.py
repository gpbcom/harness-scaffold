from __future__ import annotations

# Standard library imports
from typing import List

# First-party imports
from bootstrap_harness.contracts.contract_renderer import ContractRenderer
from bootstrap_harness.models.json_types import JsonTypes


def load_render() -> ContractRenderer:
    return ContractRenderer()


def a_contract() -> JsonTypes.Object:
    """A Proposed contract with owned, unowned and shared files, and one accepted gap."""
    return {
        "ticket": "T9.01",
        "kind": "feature",
        "study_note": {"pages": ["docs/specs/f1.md"], "files": ["src/a.py", "docs/unowned.md"]},
        "starting_commit": "abc1234def",
        "base_branch": "develop",
        "acceptance_criteria": [
            {
                "id": "AC1",
                "text": "The report lists every order.",
                "check": "pytest tests/test_a.py",
                "tasks": ["K01", "K02"],
            }
        ],
        "shared_contracts": [
            {
                "name": "OrderList",
                "kind": "api",
                "shape": "GET /v1/orders returns a list",
                "roles": ["Backend Engineer"],
            }
        ],
        "file_ownership": {
            "Backend Engineer": ["src/a.py", "src/shared.py"],
            "Test Engineer": ["src/shared.py", "tests/test_a.py"],
        },
        "tasks": [
            {
                "id": "K01",
                "title": "Tests for the report",
                "role": "Test Engineer",
                "depends_on": [],
                "files": ["tests/test_a.py"],
                "check": "pytest tests/test_a.py",
                "failing_test": True,
            },
            {
                "id": "K02",
                "title": "Build the report",
                "role": "Backend Engineer",
                "depends_on": ["K01"],
                "files": ["src/a.py"],
                "check": "ruff check src",
                "failing_test": False,
            },
        ],
        "required_checks": ["pytest tests/test_a.py", "ruff check src"],
        "handoff_evidence": ["commits", "changed files", "checks with exit codes", "blockers"],
        "flags": [
            {
                "kind": "gap",
                "code": "unowned-file",
                "subject": "docs/unowned.md",
                "roles": [],
                "message": "No role owns docs/unowned.md.",
                "accepted": {"by": "maintainer-jo", "reason": "Edited by hand later", "on": "2027-02-16T10:00:00Z"},
            },
            {
                "kind": "overlap",
                "code": "overlap",
                "subject": "src/shared.py",
                "roles": ["Backend Engineer", "Test Engineer"],
                "message": "Two roles own src/shared.py.",
                "accepted": None,
            },
        ],
        "version": 3,
        "state": "Proposed",
        "proposed_on": "2027-02-16T09:00:00Z",
        "approval": None,
        "owner": "architect-bot",
        "history": [],
        "audit": [],
    }


def row_of(markdown: str, path: str) -> str:
    rows: List[str] = [line for line in markdown.splitlines() if path in line and line.lstrip().startswith("|")]
    assert len(rows) == 1, f"Expected one table row for {path}, found {len(rows)}."
    return rows[0]

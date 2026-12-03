from __future__ import annotations

# Standard library imports
from copy import deepcopy
from typing import Dict, Optional, Union

# Third-party imports
from pydantic import JsonValue

# First-party imports
from bootstrap_harness.contracts.contract_lifecycle import ContractLifecycle

NOW = "2026-11-28T10:00:00Z"
LATER = "2026-11-29T10:00:00Z"
MAINTAINER = "maintainer-1"
APPROVAL_LABEL = "needs-maintainer-approval"


def lifecycle() -> ContractLifecycle:
    return ContractLifecycle()


def dig(value: JsonValue, *path: Union[str, int]) -> JsonValue:
    for step in path:
        if isinstance(step, int):
            assert isinstance(value, list)
            value = value[step]
        else:
            assert isinstance(value, dict)
            value = value[step]
    return value


def a_draft() -> Dict[str, JsonValue]:
    return {
        "ticket": "T9.01",
        "kind": "feature",
        "study_note": {"pages": ["docs/specs/f25.md"], "files": ["backend/a.py"]},
        "starting_commit": "a3f9c21",
        "base_branch": "develop",
        "acceptance_criteria": [{"id": "C1", "text": "A works.", "check": "pytest tests/a", "tasks": ["K01", "K02"]}],
        "shared_contracts": [{"name": "A", "kind": "api", "shape": "GET /a", "roles": ["Backend Engineer"]}],
        "file_ownership": {"Backend Engineer": ["backend/a.py"], "Test Engineer": ["tests/a.py"]},
        "tasks": [
            {
                "id": "K01",
                "title": "Tests of A",
                "role": "Test Engineer",
                "depends_on": [],
                "files": ["tests/a.py"],
                "check": "pytest tests/a",
                "failing_test": True,
            },
            {
                "id": "K02",
                "title": "Build A",
                "role": "Backend Engineer",
                "depends_on": ["K01"],
                "files": ["backend/a.py"],
                "check": "pytest tests/a",
                "failing_test": False,
            },
        ],
        "required_checks": ["pytest"],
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


def an_overlapping_draft() -> Dict[str, JsonValue]:
    contract = a_draft()
    ownership = dig(contract, "file_ownership")
    assert isinstance(ownership, dict)
    ownership["Test Engineer"] = ["tests/a.py", "backend/a.py"]
    return contract


def a_gap_draft() -> Dict[str, JsonValue]:
    contract = a_draft()
    criteria = dig(contract, "acceptance_criteria")
    assert isinstance(criteria, list)
    assert isinstance(criteria[0], dict)
    criteria[0]["check"] = ""
    return contract


def a_proposed(contract: Optional[Dict[str, JsonValue]] = None) -> Dict[str, JsonValue]:
    return lifecycle().propose(deepcopy(contract if contract is not None else a_draft()), NOW)


def a_decision(**overrides: JsonValue) -> Dict[str, JsonValue]:
    decision: Dict[str, JsonValue] = {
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
    decision.update(overrides)
    return decision


def an_approved() -> Dict[str, JsonValue]:
    result = lifecycle().decide(a_proposed(), a_decision(), LATER)
    approved = result["contract"]
    assert isinstance(approved, dict)
    return approved


def edited(contract: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
    changed = deepcopy(contract)
    changed["base_branch"] = "main"
    return changed

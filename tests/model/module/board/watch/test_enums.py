from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Dict, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.board.watch.enums import (
    CommentOutcome,
    CommentVerdict,
    GateDecision,
    MergeStatus,
    RoundGate,
)


class TestEnums:
    @pytest.mark.parametrize(
        ("enum", "expected"),
        [
            (
                CommentOutcome,
                {
                    "ANSWERED": "answered",
                    "DECLINED": "declined",
                    "FIXED": "fixed",
                    "PENDING": "pending",
                    "PLANNED": "planned",
                    "PUSHED": "pushed",
                    "REPORTED": "reported",
                },
            ),
            (
                CommentVerdict,
                {"NOT_ALLOWED": "not-allowed", "NOT_SIMPLE": "not-simple", "OWN": "own", "SIMPLE": "simple"},
            ),
            (GateDecision, {"APPROVED": "approved", "DECLINED": "declined", "WAITING": "waiting"}),
            (
                MergeStatus,
                {
                    "BEHIND": "behind",
                    "CONFLICTS": "conflicts",
                    "NO_AUTOMERGE": "no-automerge",
                    "WAITS_FOR_APPROVAL": "waits-for-approval",
                    "WAITS_FOR_CHECKS": "waits-for-checks",
                    "WILL_MERGE": "will-merge",
                },
            ),
            (
                RoundGate,
                {
                    "CODE_REVIEW": "code-review",
                    "PLAN_APPROVAL": "plan-approval",
                    "PUSHING": "pushing",
                    "QA_FLEET": "qa-fleet",
                    "RUNNING": "running",
                    "STOPPED": "stopped",
                },
            ),
        ],
    )
    def test_every_enum_has_its_members_and_values(self, enum: Type[StrEnum], expected: Dict[str, str]) -> None:
        assert {member.name: member.value for member in enum} == expected

    def test_a_gate_decision_has_no_aliased_member(self) -> None:
        assert len(GateDecision.__members__) == len(list(GateDecision))

from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.board.branch.enums import BranchAction, BranchLocation, BranchReason, BranchVerdictKind


class TestEnums:
    def test_the_branch_actions_have_their_values(self) -> None:
        expected: Dict[str, str] = {"DELETE": "delete", "NONE": "none", "REBASE": "rebase"}

        assert {action.name: action.value for action in BranchAction} == expected

    def test_the_branch_locations_have_their_values(self) -> None:
        expected: Dict[str, str] = {"BOTH": "both", "LOCAL": "local", "REMOTE": "remote"}

        assert {location.name: location.value for location in BranchLocation} == expected

    def test_the_branch_reasons_have_their_values(self) -> None:
        expected: Dict[str, str] = {
            "ANCESTOR": "ancestor",
            "INTEGRATED": "integrated",
            "NOT_COMPARABLE": "not-comparable",
            "OPEN": "open",
            "OWN_COMMITS": "own-commits",
            "PROTECTED": "protected",
            "SUPERSEDED": "superseded",
        }

        assert {reason.name: reason.value for reason in BranchReason} == expected

    def test_the_branch_verdict_kinds_have_their_values(self) -> None:
        expected: Dict[str, str] = {
            "ABANDONED": "abandoned",
            "KEEP": "keep",
            "LIVE": "live",
            "MERGED": "merged",
        }

        assert {kind.name: kind.value for kind in BranchVerdictKind} == expected

    def test_a_branch_location_is_built_from_its_value(self) -> None:
        assert BranchLocation("both") is BranchLocation.BOTH

    def test_an_unknown_branch_reason_is_refused(self) -> None:
        with pytest.raises(ValueError, match="not a valid BranchReason"):
            BranchReason("not_comparable")

    @pytest.mark.parametrize("member", [*BranchAction, *BranchLocation, *BranchReason, *BranchVerdictKind])
    def test_every_value_is_kebab_case(self, member: StrEnum) -> None:
        assert "_" not in member.value
        assert member.value == member.value.lower()

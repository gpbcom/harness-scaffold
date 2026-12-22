from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.board.issue.enums import CustomerIssueKind


class TestEnums:
    def test_the_customer_issue_kinds_have_their_values(self) -> None:
        expected: Dict[str, str] = {"BUG": "bug", "FEATURE": "feature"}

        assert {kind.name: kind.value for kind in CustomerIssueKind} == expected

    def test_a_customer_issue_kind_is_built_from_its_value(self) -> None:
        assert CustomerIssueKind("feature") is CustomerIssueKind.FEATURE

    def test_an_unknown_customer_issue_kind_is_refused(self) -> None:
        with pytest.raises(ValueError, match="not a valid CustomerIssueKind"):
            CustomerIssueKind("question")

    @pytest.mark.parametrize("member", list(CustomerIssueKind))
    def test_every_value_is_kebab_case(self, member: CustomerIssueKind) -> None:
        assert "_" not in member.value
        assert member.value == member.value.lower()

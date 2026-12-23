from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.approval.enums import ApprovalKind


class TestEnums:
    def test_the_approval_kinds_have_their_values(self) -> None:
        assert ApprovalKind.PLAN.value == "plan"
        assert ApprovalKind.PUSH.value == "push"
        assert ApprovalKind.RELEASE.value == "release"

    def test_the_approval_kind_has_exactly_its_three_members(self) -> None:
        assert [kind.name for kind in ApprovalKind] == ["PLAN", "PUSH", "RELEASE"]

    @pytest.mark.parametrize("kind", list(ApprovalKind))
    def test_every_value_is_kebab_case(self, kind: ApprovalKind) -> None:
        assert "_" not in kind.value
        assert kind.value == kind.value.lower()

    @pytest.mark.parametrize("kind", list(ApprovalKind))
    def test_every_member_is_a_string(self, kind: ApprovalKind) -> None:
        assert isinstance(kind, str)

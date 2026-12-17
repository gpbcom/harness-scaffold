from __future__ import annotations

# Standard library imports
from enum import Enum
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.engine.orchestrator.limit.credit.wait.enums import CreditWaitReason


class TestEnums:
    @pytest.mark.parametrize(
        ("member", "value"),
        [
            (CreditWaitReason.RATE_LIMITED, "rate-limited"),
            (CreditWaitReason.REQUESTS_SPENT, "requests-spent"),
            (CreditWaitReason.TOKENS_SPENT, "tokens-spent"),
        ],
    )
    def test_each_credit_wait_reason_has_its_kebab_case_value(self, member: CreditWaitReason, value: str) -> None:
        assert member.value == value
        assert CreditWaitReason(value) is member

    def test_the_credit_wait_reason_has_three_members(self) -> None:
        assert len(list(CreditWaitReason)) == 3

    @pytest.mark.parametrize("enum", [CreditWaitReason])
    def test_every_value_is_unique_and_holds_no_underscore(self, enum: Type[Enum]) -> None:
        values = [member.value for member in enum]
        assert len(set(values)) == len(values)
        assert all("_" not in value for value in values)

    def test_an_unknown_credit_wait_reason_is_refused(self) -> None:
        with pytest.raises(ValueError, match="sleeping"):
            CreditWaitReason("sleeping")

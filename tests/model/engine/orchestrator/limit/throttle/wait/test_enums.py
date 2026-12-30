from __future__ import annotations

# Standard library imports
from enum import Enum
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.engine.orchestrator.limit.throttle.wait.enums import ThrottleWaitReason


class TestEnums:
    @pytest.mark.parametrize(
        ("member", "value"),
        [
            (ThrottleWaitReason.RATE_LIMITED, "rate-limited"),
            (ThrottleWaitReason.RUNNING_FULL, "running-full"),
            (ThrottleWaitReason.STARTS_SPENT, "starts-spent"),
        ],
    )
    def test_each_throttle_wait_reason_has_its_kebab_case_value(self, member: ThrottleWaitReason, value: str) -> None:
        assert member.value == value
        assert ThrottleWaitReason(value) is member

    def test_the_throttle_wait_reason_has_three_members(self) -> None:
        assert len(list(ThrottleWaitReason)) == 3

    @pytest.mark.parametrize("enum", [ThrottleWaitReason])
    def test_every_value_is_unique_and_holds_no_underscore(self, enum: Type[Enum]) -> None:
        values = [member.value for member in enum]
        assert len(set(values)) == len(values)
        assert all("_" not in value for value in values)

    def test_an_unknown_throttle_wait_reason_is_refused(self) -> None:
        with pytest.raises(ValueError, match="sleeping"):
            ThrottleWaitReason("sleeping")

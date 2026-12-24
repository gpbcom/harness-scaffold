from __future__ import annotations

from typing import List

import pytest

from hscaffold.model.module.lifecycle.workflow.refusal.enums import PackRefusalReason


class TestEnums:
    @pytest.mark.parametrize(
        ("member", "value"),
        [
            (PackRefusalReason.ENGINE_RANGE, "engine-range"),
            (PackRefusalReason.NOT_NEUTRAL, "not-neutral"),
            (PackRefusalReason.SIGNATURE, "signature"),
            (PackRefusalReason.UNSIGNED, "unsigned"),
        ],
    )
    def test_a_refusal_reason_has_its_kebab_case_value(self, member: PackRefusalReason, value: str) -> None:
        assert member.value == value
        assert PackRefusalReason(value) is member

    def test_a_refusal_reason_has_four_unique_members(self) -> None:
        values: List[str] = [reason.value for reason in PackRefusalReason]

        assert len(values) == 4
        assert len(set(values)) == 4

    def test_an_unknown_refusal_reason_is_refused(self) -> None:
        with pytest.raises(ValueError, match="engine_range"):
            PackRefusalReason("engine_range")

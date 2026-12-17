from __future__ import annotations

import pytest

from hscaffold.module.setup.init.resume.enums import ResumeOutcome


class TestEnums:
    @pytest.mark.parametrize(
        ("member", "value"),
        [
            (ResumeOutcome.DECLINED, "declined"),
            (ResumeOutcome.NO_SETUP, "no-setup"),
            (ResumeOutcome.RESUMED, "resumed"),
        ],
    )
    def test_each_resume_outcome_has_its_kebab_case_value(self, member: ResumeOutcome, value: str) -> None:
        assert member.value == value
        assert ResumeOutcome(value) is member

    def test_the_resume_outcome_has_three_members(self) -> None:
        assert len(list(ResumeOutcome)) == 3

    def test_an_unknown_resume_outcome_is_refused(self) -> None:
        with pytest.raises(ValueError, match="stopped"):
            ResumeOutcome("stopped")

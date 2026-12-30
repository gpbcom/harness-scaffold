from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus


class TestEnums:
    @pytest.mark.parametrize(
        ("member", "value"),
        [
            (CheckSection.BOTH_SCOPES, "both-scopes"),
            (CheckSection.DRIFT, "drift"),
            (CheckSection.GIT_HOST, "git-host"),
            (CheckSection.GLOBAL_SCOPE, "global-scope"),
            (CheckSection.PROJECT_SCOPE, "project-scope"),
            (CheckStatus.FAIL, "fail"),
            (CheckStatus.INFO, "info"),
            (CheckStatus.OK, "ok"),
            (CheckStatus.WARN, "warn"),
        ],
    )
    def test_each_member_has_its_kebab_case_value(self, member: StrEnum, value: str) -> None:
        assert member.value == value
        assert type(member)(value) is member

    def test_the_team_section_has_its_kebab_case_value(self) -> None:
        assert CheckSection.TEAM.value == "team"
        assert CheckSection("team") is CheckSection.TEAM

    def test_the_capture_section_has_its_kebab_case_value(self) -> None:
        assert CheckSection.CAPTURE.value == "capture"
        assert CheckSection("capture") is CheckSection.CAPTURE

    @pytest.mark.parametrize("enum", [CheckSection, CheckStatus])
    def test_every_value_is_kebab_case_and_unique(self, enum: Type[StrEnum]) -> None:
        values = [member.value for member in enum]
        assert len(set(values)) == len(values)
        assert all("_" not in value and value == value.lower() for value in values)

    def test_the_members_are_counted(self) -> None:
        assert len(list(CheckSection)) == 7
        assert len(list(CheckStatus)) == 4

    @pytest.mark.parametrize("enum", [CheckSection, CheckStatus])
    def test_an_unknown_value_is_refused(self, enum: Type[StrEnum]) -> None:
        with pytest.raises(ValueError, match="storage"):
            enum("storage")

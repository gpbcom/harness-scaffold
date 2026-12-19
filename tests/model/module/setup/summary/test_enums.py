from __future__ import annotations

from enum import Enum
from typing import Type

import pytest

from hscaffold.model.module.setup.summary.enums import SummaryChoice, SummaryGroupKind, SummaryStep


class TestEnums:
    @pytest.mark.parametrize(
        ("member", "value"),
        [
            (SummaryChoice.EDIT, "edit"),
            (SummaryChoice.NO, "no"),
            (SummaryChoice.YES, "yes"),
            (SummaryGroupKind.AI_TOOL, "ai-tool"),
            (SummaryGroupKind.HARNESS, "harness"),
            (SummaryGroupKind.MODULE, "module"),
            (SummaryGroupKind.SKELETON, "skeleton"),
            (SummaryStep.AI_TOOLS, "ai-tools"),
            (SummaryStep.GIT, "git"),
            (SummaryStep.LANGUAGES, "languages"),
            (SummaryStep.MODULES, "modules"),
            (SummaryStep.PROJECT, "project"),
            (SummaryStep.PROJECT_MANAGEMENT, "project-management"),
        ],
    )
    def test_each_member_has_its_kebab_case_value(self, member: SummaryChoice, value: str) -> None:
        assert member.value == value
        assert type(member)(value) is member

    def test_the_ci_member_is_the_pipeline_of_the_git_host(self) -> None:
        assert SummaryGroupKind.CI.value == "ci"
        assert SummaryGroupKind("ci") is SummaryGroupKind.CI
        assert [member.value for member in SummaryGroupKind] == ["ai-tool", "ci", "harness", "module", "skeleton"]

    @pytest.mark.parametrize(("enum", "count"), [(SummaryChoice, 3), (SummaryGroupKind, 5), (SummaryStep, 6)])
    def test_each_enum_has_its_members_and_unique_values(self, enum: Type[Enum], count: int) -> None:
        values = [member.value for member in enum]
        assert len(values) == count
        assert len(set(values)) == count

    @pytest.mark.parametrize("enum", [SummaryChoice, SummaryGroupKind, SummaryStep])
    def test_an_unknown_value_is_refused(self, enum: Type[Enum]) -> None:
        with pytest.raises(ValueError, match="maybe"):
            enum("maybe")

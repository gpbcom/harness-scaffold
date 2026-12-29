from __future__ import annotations

# Standard library imports
from enum import Enum
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentStatus, AgentTier, AgentTool


class TestEnums:
    def test_the_tiers_have_their_values(self) -> None:
        assert AgentTier.STRONG.value == "strong"
        assert AgentTier.MID.value == "mid"
        assert AgentTier.LIGHT.value == "light"

    def test_the_tools_have_their_values(self) -> None:
        assert AgentTool.READ.value == "read"
        assert AgentTool.SEARCH.value == "search"
        assert AgentTool.EDIT.value == "edit"
        assert AgentTool.WRITE.value == "write"
        assert AgentTool.SHELL.value == "shell"

    def test_the_kinds_have_their_values(self) -> None:
        assert AgentKind.PLANNER.value == "planner"
        assert AgentKind.EFFICIENCY_ANALYST.value == "efficiency-analyst"
        assert AgentKind.TEST_WRITER.value == "test-writer"
        assert AgentKind.FRONTEND_IMPLEMENTER.value == "frontend-implementer"
        assert AgentKind.TICKET_WRITER.value == "ticket-writer"
        assert AgentKind.DOC_WRITER.value == "doc-writer"
        assert AgentKind.RUNNER.value == "runner"

    def test_the_role_kinds_have_their_values(self) -> None:
        assert AgentKind.SCREEN_DRAWER.value == "screen-drawer"
        assert AgentKind.MOCKUP_DRAWER.value == "mockup-drawer"
        assert AgentKind.SPEC_WRITER.value == "spec-writer"
        assert AgentKind.SPEC_REVIEWER.value == "spec-reviewer"
        assert AgentKind.SPEC_JUDGE.value == "spec-judge"
        assert AgentKind.DATA_MODELLER.value == "data-modeller"
        assert AgentKind.INTERVIEWER.value == "interviewer"
        assert AgentKind.PERSONA_WRITER.value == "persona-writer"
        assert AgentKind.SCENARIO_WRITER.value == "scenario-writer"
        assert AgentKind.QA_TRIAGER.value == "qa-triager"
        assert AgentKind.CONVENTION_ANALYST.value == "convention-analyst"

    def test_the_statuses_have_their_values(self) -> None:
        assert AgentStatus.DONE.value == "done"
        assert AgentStatus.BLOCKED.value == "blocked"
        assert AgentStatus.FAILED.value == "failed"

    def test_each_enum_has_exactly_its_pinned_members(self) -> None:
        assert [kind.value for kind in AgentKind] == [
            "planner",
            "reviewer",
            "efficiency-analyst",
            "implementer",
            "test-writer",
            "frontend-implementer",
            "integrator",
            "ticket-writer",
            "explainer",
            "doc-writer",
            "scribe",
            "verifier",
            "runner",
            "screen-drawer",
            "mockup-drawer",
            "spec-writer",
            "spec-reviewer",
            "spec-judge",
            "data-modeller",
            "interviewer",
            "persona-writer",
            "scenario-writer",
            "qa-triager",
            "convention-analyst",
        ]
        assert [status.value for status in AgentStatus] == ["done", "blocked", "failed"]
        assert [tier.value for tier in AgentTier] == ["strong", "mid", "light"]
        assert [tool.value for tool in AgentTool] == ["read", "search", "edit", "write", "shell"]

    @pytest.mark.parametrize("enum_class", [AgentKind, AgentStatus, AgentTier, AgentTool])
    def test_every_value_is_kebab_case(self, enum_class: Type[Enum]) -> None:
        values: List[str] = [member.value for member in enum_class]

        assert all("_" not in value and value == value.lower() for value in values)

    @pytest.mark.parametrize("enum_class", [AgentKind, AgentStatus, AgentTier, AgentTool])
    def test_every_value_maps_to_exactly_one_member(self, enum_class: Type[Enum]) -> None:
        values: List[str] = [member.value for member in enum_class]

        assert len(set(values)) == len(values)
        assert len(enum_class.__members__) == len(list(enum_class))

    def test_a_member_is_built_from_its_value(self) -> None:
        assert AgentKind("test-writer") is AgentKind.TEST_WRITER
        assert AgentStatus("blocked") is AgentStatus.BLOCKED
        assert AgentTier("mid") is AgentTier.MID
        assert AgentTool("shell") is AgentTool.SHELL

    def test_a_member_equals_its_value_string(self) -> None:
        assert AgentKind.SCRIBE == "scribe"
        assert AgentStatus.FAILED == "failed"
        assert AgentTier.STRONG == "strong"
        assert AgentTool.EDIT == "edit"

    @pytest.mark.parametrize(
        ("enum_class", "value"),
        [(AgentKind, "wizard"), (AgentStatus, "pending"), (AgentTier, "huge"), (AgentTool, "browse")],
    )
    def test_an_unknown_value_is_refused(self, enum_class: Type[Enum], value: str) -> None:
        with pytest.raises(ValueError, match=value):
            enum_class(value)

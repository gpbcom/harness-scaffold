from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.extension.adapter.ai.run.request.exception import SEAgentRequestInvalidPrompt

ADDITION = "Name the file and line of every claim."
HEADING = "Personal additions to this brief:"


class TestAgentRunRequestBuilderBrief:
    @pytest.mark.parametrize("max_turns", [None, 17], ids=["no-turn-limit", "turn-limit"])
    def test_without_a_brief_the_prompt_is_the_one_of_today(self, max_turns: Optional[int]) -> None:
        builder = AgentRunRequestBuilder()
        lines = [] if max_turns is None else [builder.TURN_LIMIT_LINE.format(max_turns=max_turns)]
        lines.append(builder.TIME_LIMIT_LINE.format(timeout_s=600))
        request = builder.build("K01", AgentKind.PLANNER, "Plan it.\n", "/work/tree", 600, max_turns=max_turns)
        assert request.prompt == "Plan it.\n\n" + "\n".join(lines)

    def test_an_empty_set_of_briefs_changes_nothing(self) -> None:
        builder = AgentRunRequestBuilder()
        builder.apply_briefs({})
        request = builder.build("K01", AgentKind.PLANNER, "Plan it.", "/work/tree", 600)
        assert request.prompt == "Plan it.\n\n" + builder.TIME_LIMIT_LINE.format(timeout_s=600)

    def test_the_heading_of_a_personal_addition_is_fixed(self) -> None:
        assert AgentRunRequestBuilder.PERSONAL_BRIEF_HEADING == HEADING

    @pytest.mark.parametrize("max_turns", [None, 17], ids=["no-turn-limit", "turn-limit"])
    def test_the_addition_comes_after_the_prompt_and_before_the_limit_lines(self, max_turns: Optional[int]) -> None:
        builder = AgentRunRequestBuilder()
        builder.apply_briefs({AgentKind.PLANNER: ADDITION})
        lines = [] if max_turns is None else [builder.TURN_LIMIT_LINE.format(max_turns=max_turns)]
        lines.append(builder.TIME_LIMIT_LINE.format(timeout_s=600))
        request = builder.build("K01", AgentKind.PLANNER, "Plan it.\n", "/work/tree", 600, max_turns=max_turns)
        assert request.prompt == f"Plan it.\n\n{HEADING}\n\n{ADDITION}\n\n" + "\n".join(lines)

    def test_the_prompt_of_another_kind_is_unchanged(self) -> None:
        builder = AgentRunRequestBuilder()
        builder.apply_briefs({AgentKind.PLANNER: ADDITION})
        request = builder.build("K01", AgentKind.REVIEWER, "Review it.", "/work/tree", 600)
        assert request.prompt == "Review it.\n\n" + builder.TIME_LIMIT_LINE.format(timeout_s=600)

    def test_a_personal_prompt_is_the_prompt_then_the_heading_then_the_addition(self) -> None:
        builder = AgentRunRequestBuilder()
        builder.apply_briefs({AgentKind.PLANNER: ADDITION})
        assert builder.personal("Plan it.\n\n", AgentKind.PLANNER) == f"Plan it.\n\n{HEADING}\n\n{ADDITION}"

    def test_a_personal_prompt_of_a_kind_without_an_addition_is_the_prompt(self) -> None:
        builder = AgentRunRequestBuilder()
        builder.apply_briefs({AgentKind.PLANNER: ADDITION})
        assert builder.personal("Review it.\n", AgentKind.REVIEWER) == "Review it.\n"

    def test_an_addition_is_stripped(self) -> None:
        builder = AgentRunRequestBuilder()
        builder.apply_briefs({AgentKind.PLANNER: f"\n  {ADDITION}  \n\n"})
        assert builder.brief_for(AgentKind.PLANNER) == ADDITION

    @pytest.mark.parametrize("blank", ["", "   ", "\n\t\n"], ids=["empty", "spaces", "lines"])
    def test_a_blank_addition_is_dropped(self, blank: str) -> None:
        builder = AgentRunRequestBuilder()
        builder.apply_briefs({AgentKind.PLANNER: blank, AgentKind.REVIEWER: ADDITION})
        assert builder.brief_for(AgentKind.PLANNER) is None
        assert builder.brief_for(AgentKind.REVIEWER) == ADDITION
        request = builder.build("K01", AgentKind.PLANNER, "Plan it.", "/work/tree", 600)
        assert request.prompt == "Plan it.\n\n" + builder.TIME_LIMIT_LINE.format(timeout_s=600)

    def test_applying_briefs_replaces_the_previous_ones(self) -> None:
        builder = AgentRunRequestBuilder()
        builder.apply_briefs({AgentKind.PLANNER: ADDITION})
        builder.apply_briefs({AgentKind.REVIEWER: "Be brief."})
        assert builder.brief_for(AgentKind.PLANNER) is None
        assert builder.brief_for(AgentKind.REVIEWER) == "Be brief."

    def test_each_kind_has_its_addition_or_none(self) -> None:
        builder = AgentRunRequestBuilder()
        assert builder.brief_for(AgentKind.PLANNER) is None
        builder.apply_briefs({AgentKind.PLANNER: ADDITION})
        assert builder.brief_for(AgentKind.PLANNER) == ADDITION
        assert builder.brief_for(AgentKind.IMPLEMENTER) is None

    @pytest.mark.parametrize("blank", ["", "   "], ids=["empty", "spaces"])
    def test_a_blank_prompt_gets_no_addition_and_is_still_refused(self, blank: str) -> None:
        builder = AgentRunRequestBuilder()
        builder.apply_briefs({AgentKind.PLANNER: ADDITION})
        with pytest.raises(SEAgentRequestInvalidPrompt):
            builder.build("K01", AgentKind.PLANNER, blank, "/work/tree", 600)

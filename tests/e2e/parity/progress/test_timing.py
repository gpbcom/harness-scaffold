from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import List

import pytest

from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.extension.catalog.enums import ReasoningLevel
from hscaffold.model.module.ticket.timing.call.call import AgentCall
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.timing.step.step import TicketSteps
from hscaffold.module.ticket.timing.timing import TicketTimings
from tests.module.rule.efficiency.fact.helpers import a_call


class TestTimingParity:
    @pytest.mark.parametrize(
        ("kind", "model"),
        [
            (AgentKind.PLANNER, "opus"),
            (AgentKind.REVIEWER, "opus"),
            (AgentKind.EFFICIENCY_ANALYST, "opus"),
            (AgentKind.IMPLEMENTER, "sonnet"),
            (AgentKind.TEST_WRITER, "sonnet"),
            (AgentKind.FRONTEND_IMPLEMENTER, "sonnet"),
            (AgentKind.INTEGRATOR, "sonnet"),
            (AgentKind.TICKET_WRITER, "sonnet"),
            (AgentKind.EXPLAINER, "sonnet"),
            (AgentKind.DOC_WRITER, "haiku"),
            (AgentKind.SCRIBE, "haiku"),
            (AgentKind.VERIFIER, "haiku"),
            (AgentKind.RUNNER, "haiku"),
        ],
    )
    def test_each_agent_kind_runs_on_the_model_of_its_tier(self, kind: AgentKind, model: str, tmp_path: Path) -> None:
        """Proves the parity row of ``TKT-7``."""
        request = AgentRunRequestBuilder().build("K01", kind, "Do the work.", str(tmp_path), 60)

        assert ClaudeCodeAdapter().model_for_tier(request.tier) == model

    def test_each_step_of_a_ticket_records_its_agent_and_model(self, tmp_path: Path) -> None:
        """Proves the parity row of ``TKT-7``."""
        adapter = ClaudeCodeAdapter()
        request = AgentRunRequestBuilder().build("K01", AgentKind.IMPLEMENTER, "Do the work.", str(tmp_path), 60)
        steps = TicketSteps(tmp_path)

        steps.record(steps.step(a_call("c1"), request, adapter, 12))

        (step,) = steps.steps()
        assert (step.agent, step.provider, step.model, step.turns) == ("implementer", "anthropic", "sonnet", 12)

    @pytest.mark.xfail(strict=True, reason="The engine lacks a reasoning level for each agent kind.")
    @pytest.mark.parametrize(
        ("kind", "level"),
        [
            (AgentKind.PLANNER, ReasoningLevel.HIGH),
            (AgentKind.IMPLEMENTER, ReasoningLevel.MEDIUM),
            (AgentKind.RUNNER, ReasoningLevel.LOW),
        ],
    )
    def test_each_agent_kind_has_its_reasoning_level(
        self, kind: AgentKind, level: ReasoningLevel, tmp_path: Path
    ) -> None:
        """Proves the parity row of ``TKT-7``."""
        request = AgentRunRequestBuilder().build("K01", kind, "Do the work.", str(tmp_path), 60)

        assert request.reasoning == level

    @pytest.mark.xfail(strict=True, reason="The engine lacks a turn limit for each agent.")
    def test_an_agent_of_the_default_tool_has_a_turn_limit(self) -> None:
        """Proves the parity row of ``TKT-7``."""
        builder = AgentRunRequestBuilder()

        limit = builder.turn_limit(ClaudeCodeAdapter(), builder.tier_for(AgentKind.PLANNER))

        assert limit is not None

    def test_the_calls_of_a_ticket_are_timed_and_counted_once(self, tmp_path: Path) -> None:
        """Proves the parity row of ``TKT-10``."""
        timings = TicketTimings(tmp_path)
        first = a_call("c1", seconds=60, tokens={"model-a": 100})
        second = a_call("c2", seconds=30, tokens={"model-a": 5, "model-b": 7}, offset_s=100)

        recorded: List[bool] = [timings.record(call) for call in (first, second, first)]

        assert recorded == [True, True, False]
        (total,) = timings.totals(timings.calls())
        assert (total.calls, total.duration_s, total.model_dump()["tokens"]) == (2, 90, {"model-a": 105, "model-b": 7})
        assert "## Timings" in (tmp_path / "PROGRESS.md").read_text(encoding="utf-8")

    def test_tokens_that_are_not_known_are_never_estimated(self, tmp_path: Path) -> None:
        """Proves the parity row of ``TKT-10``."""
        timings = TicketTimings(tmp_path)

        timings.record(a_call("c1", tokens=None))

        (total,) = timings.totals(timings.calls())
        assert total.tokens is None
        assert "not known" in (tmp_path / "PROGRESS.md").read_text(encoding="utf-8")

    def test_an_event_is_written_with_its_time(self, tmp_path: Path) -> None:
        """Proves the parity row of ``TKT-10``."""
        progress = TicketProgressFile(tmp_path)

        progress.add_event("Plan written.", datetime(2026, 1, 1, 10, 30, tzinfo=UTC))

        assert progress.events() == ["Plan written."]
        (row,) = [
            line for line in (tmp_path / "PROGRESS.md").read_text(encoding="utf-8").splitlines() if "Plan" in line
        ]
        assert "2026-01-01" in row
        assert "10:30" in row

    @pytest.mark.xfail(strict=True, reason="The engine lacks the overall time of a ticket and between its runs.")
    def test_the_overall_time_of_a_ticket_is_written(self, tmp_path: Path, spread_calls: List[AgentCall]) -> None:
        """Proves the parity row of ``TKT-10``."""
        timings = TicketTimings(tmp_path)
        for call in spread_calls:
            timings.record(call)

        assert "3660" in (tmp_path / "PROGRESS.md").read_text(encoding="utf-8")

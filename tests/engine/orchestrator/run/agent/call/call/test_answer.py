from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, ClassVar, List

import pytest

from hscaffold.engine.orchestrator.run.agent.call.call import OneShotAgent
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentAnswerInvalid, SEAgentNotDone
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from tests.engine.orchestrator.run.agent.call.call.conftest import RecordingAiToolAdapter
from tests.engine.orchestrator.run.agent.call.verdict.stand_in_verdict import StandInVerdict


class TestAnswer:
    DONE: ClassVar[str] = '{"status": "done", "verdict": "ANSWER-MARKER-3391"}'

    def test_a_done_run_gives_a_typed_answer_without_the_status_of_the_run(
        self, call_of: Callable[..., OneShotAgent[StandInVerdict]], script_of: Callable[..., str]
    ) -> None:
        call = call_of(script_of(self.DONE))

        asyncio.run(call.execute())

        assert call.answer == StandInVerdict(verdict="ANSWER-MARKER-3391")
        assert call.attempts == 1
        assert call.waited_s >= 0.0

    def test_the_answer_is_none_before_the_call_runs(
        self, call_of: Callable[..., OneShotAgent[StandInVerdict]], script_of: Callable[..., str]
    ) -> None:
        call = call_of(script_of(self.DONE))

        assert call.answer is None
        assert call.record is None
        assert call.attempts == 0

    @pytest.mark.parametrize("kind", [AgentKind.PLANNER, AgentKind.IMPLEMENTER, AgentKind.SPEC_JUDGE])
    def test_the_request_carries_the_tier_tools_timeout_and_kind_of_the_catalogue(
        self,
        kind: AgentKind,
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
        folders_of_runs: Callable[[], List[Path]],
        adapter: RecordingAiToolAdapter,
    ) -> None:
        catalogue = AgentRunRequestBuilder()
        call = call_of(script_of(self.DONE), kind=kind)

        asyncio.run(call.execute())

        (request,) = adapter.requests
        assert request.agent_kind is kind
        assert request.task_id == "T9.77"
        assert request.tier is catalogue.tier_for(kind)
        assert request.tools == catalogue.tools_for(kind)
        assert request.timeout_s == catalogue.timeout_for(kind)
        time_limit = catalogue.TIME_LIMIT_LINE.format(timeout_s=catalogue.timeout_for(kind))
        assert request.prompt == f"Judge the plan. BRIEF-MARKER-5512\n\n{time_limit}"
        assert request.max_turns is None
        assert Path(request.worktree).name == folders_of_runs()[0].name

    def test_the_adapter_of_the_call_is_the_one_the_routing_names_for_the_kind(
        self,
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
        adapter: RecordingAiToolAdapter,
        other_adapter: RecordingAiToolAdapter,
    ) -> None:
        call = call_of(script_of(self.DONE), routing={"planner": "codex"})

        asyncio.run(call.execute())

        assert adapter.requests == []
        assert len(other_adapter.requests) == 1
        assert call.record is not None
        assert call.record.tool == "codex"

    @pytest.mark.parametrize(
        ("reply", "status"),
        [
            ('{"status": "blocked"}', "blocked"),
            ('{"status": "failed", "verdict": "no"}', "failed"),
            ("All done.", "done"),
        ],
    )
    def test_a_run_that_is_not_done_with_a_result_is_refused_with_its_status(
        self,
        reply: str,
        status: str,
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
    ) -> None:
        call = call_of(script_of(reply))

        with pytest.raises(SEAgentNotDone) as caught:
            asyncio.run(call.execute())

        assert caught.value.status == status
        assert caught.value.task_id == "T9.77"
        assert call.answer is None

    @pytest.mark.parametrize(
        ("reply", "field"),
        [
            ('{"verdict": ["ANSWER-MARKER-9000"]}', "verdict"),
            ('{"status": "done"}', "verdict"),
            ('{"verdict": "ANSWER-MARKER-3391", "extra": "ANSWER-MARKER-9000"}', "extra"),
        ],
    )
    def test_a_refused_result_names_the_kind_task_and_field_and_never_the_answer(
        self,
        reply: str,
        field: str,
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
    ) -> None:
        call = call_of(script_of(reply))

        with pytest.raises(SEAgentAnswerInvalid) as caught:
            asyncio.run(call.execute())

        message = str(caught.value)
        assert caught.value.kind == "planner"
        assert caught.value.field == field
        assert caught.value.task_id == "T9.77"
        assert "planner" in message
        assert "T9.77" in message
        assert field in message
        assert "ANSWER-MARKER" not in message
        assert call.answer is None

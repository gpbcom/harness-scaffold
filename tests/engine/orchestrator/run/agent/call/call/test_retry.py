from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, ClassVar, List, Type

import pytest

from hscaffold.engine.orchestrator.run.agent.call.call import OneShotAgent
from hscaffold.engine.orchestrator.run.agent.exception import (
    SEAgentAnswerInvalid,
    SEAgentNotDone,
    SEAgentOutputUnreadable,
    SEAgentRunError,
    SEAgentTimeout,
    SEAgentUnavailable,
)
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from tests.engine.orchestrator.run.agent.call.call.conftest import RecordingAiToolAdapter
from tests.engine.orchestrator.run.agent.call.verdict.stand_in_verdict import StandInVerdict


class TestRetry:
    DONE: ClassVar[str] = '{"status": "done", "verdict": "yes"}'
    REFUSED: ClassVar[str] = '{"verdict": 4}'
    BLOCKED: ClassVar[str] = '{"status": "blocked"}'
    UNREADABLE: ClassVar[str] = ""

    def test_the_shipped_policy_is_the_one_of_the_one_off_agent(self) -> None:
        assert OneShotAgent.POLICY == "agent.default"

    @pytest.mark.parametrize(
        ("reply", "error"),
        [
            (REFUSED, SEAgentAnswerInvalid),
            (BLOCKED, SEAgentNotDone),
            (UNREADABLE, SEAgentOutputUnreadable),
        ],
    )
    def test_a_bad_answer_starts_a_second_agent_run_and_then_is_raised(
        self,
        reply: str,
        error: Type[SEAgentRunError],
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
        folders_of_runs: Callable[[], List[Path]],
    ) -> None:
        call = call_of(script_of(reply))

        with pytest.raises(error):
            asyncio.run(call.execute())

        assert call.attempts == 2
        assert len(folders_of_runs()) == 2

    @pytest.mark.parametrize("first", [REFUSED, BLOCKED, UNREADABLE])
    def test_a_second_attempt_that_succeeds_returns_its_answer(
        self,
        first: str,
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
        folders_of_runs: Callable[[], List[Path]],
    ) -> None:
        call = call_of(script_of(first, self.DONE))

        asyncio.run(call.execute())

        assert call.answer == StandInVerdict(verdict="yes")
        assert call.attempts == 2
        assert len(folders_of_runs()) == 2

    def test_a_missing_tool_is_not_retried(
        self,
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
        missing_adapter: RecordingAiToolAdapter,
        folders_of_runs: Callable[[], List[Path]],
    ) -> None:
        call = call_of(script_of(self.DONE), tool=missing_adapter)

        with pytest.raises(SEAgentUnavailable):
            asyncio.run(call.execute())

        assert call.attempts == 1
        assert folders_of_runs() == []

    def test_a_timeout_is_not_retried(
        self,
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
        requests_with_timeout: Callable[[AgentKind, int], AgentRunRequestBuilder],
        adapter: RecordingAiToolAdapter,
    ) -> None:
        call = call_of(
            script_of(self.DONE, before="import time\ntime.sleep(60)"),
            kind=AgentKind.IMPLEMENTER,
            requests=requests_with_timeout(AgentKind.IMPLEMENTER, 1),
        )

        with pytest.raises(SEAgentTimeout):
            asyncio.run(call.execute())

        assert call.attempts == 1
        assert len(adapter.requests) == 1

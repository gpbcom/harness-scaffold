from __future__ import annotations

# Standard library imports
import asyncio
import json
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.agent.retry.factory.factory import AgentRetryFactory
from hscaffold.engine.orchestrator.run.agent.retry.retry import AgentRetry
from hscaffold.model.engine.orchestrator.run.agent.enums import AgentEndCause
from hscaffold.model.engine.orchestrator.worktree.worktree import Worktree
from hscaffold.model.extension.adapter.ai.run.enums import AgentStatus
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.engine.orchestrator.run.agent.retry.stand_in_tool import StandInEndingAdapter


class TestAgentRetry:
    def _run(self, counter: Path, mode: str, request: AgentRequest, worktree: Worktree) -> AgentRetry:
        retry = AgentRetryFactory(StandInEndingAdapter(counter, mode), request, worktree).create()
        asyncio.run(retry.execute())
        return retry

    def _prompts(self, counter: Path) -> List[str]:
        lines = counter.with_suffix(".prompts").read_text(encoding="utf-8").splitlines()
        return [json.loads(line) for line in lines]

    @pytest.mark.parametrize(
        ("mode", "cause"),
        [("turns-once", AgentEndCause.TURN_LIMIT), ("context-once", AgentEndCause.OUT_OF_CONTEXT)],
    )
    def test_an_agent_that_ends_without_its_result_is_run_once_more(
        self, counter: Path, agent_request: AgentRequest, worktree: Worktree, mode: str, cause: AgentEndCause
    ) -> None:
        retry = self._run(counter, mode, agent_request, worktree)
        assert counter.read_text(encoding="utf-8") == "2"
        assert (retry.attempts, retry.retried, retry.failed, retry.cause) == (2, True, False, cause)
        assert retry.causes == [cause]
        assert retry.result is not None
        assert retry.result.status == AgentStatus.DONE
        assert {entry.key: entry.value for entry in retry.result.output.result or []} == {
            "status": "done",
            "note": "ANSWERED-6630",
        }

    @pytest.mark.parametrize(
        ("mode", "cause"),
        [("turns-once", "turn-limit"), ("context-once", "out-of-context")],
    )
    def test_the_second_prompt_holds_the_cause_the_work_and_the_notes(
        self, counter: Path, agent_request: AgentRequest, worktree: Worktree, mode: str, cause: str
    ) -> None:
        self._run(counter, mode, agent_request, worktree)
        first, second = self._prompts(counter)
        assert first == agent_request.prompt
        assert second.startswith(agent_request.prompt)
        assert f"({cause})" in second
        assert "Continue from your earlier work." in second
        assert "src/app.py" in second
        assert "EARLIER-NOTES-5512" in second

    def test_an_agent_that_ends_out_of_turns_twice_fails_after_exactly_two_runs(
        self, counter: Path, agent_request: AgentRequest, worktree: Worktree
    ) -> None:
        retry = self._run(counter, "turns-always", agent_request, worktree)
        assert counter.read_text(encoding="utf-8") == "2"
        assert (retry.attempts, retry.retried, retry.failed) == (2, True, True)
        assert retry.causes == [AgentEndCause.TURN_LIMIT, AgentEndCause.TURN_LIMIT]
        assert retry.result is not None
        assert retry.result.status == AgentStatus.FAILED
        assert retry.result.status != AgentStatus.DONE
        assert retry.result.task_id == agent_request.task_id
        assert retry.result.output.text == "The agent ended without its result twice: turn-limit."
        assert retry.result.started <= retry.result.ended

    def test_an_agent_that_answers_at_once_is_not_retried(
        self, counter: Path, agent_request: AgentRequest, worktree: Worktree
    ) -> None:
        retry = self._run(counter, "answer", agent_request, worktree)
        assert counter.read_text(encoding="utf-8") == "1"
        assert (retry.attempts, retry.retried, retry.failed, retry.cause, retry.causes) == (1, False, False, None, [])
        assert retry.result is not None
        assert retry.result.status == AgentStatus.DONE
        assert {entry.key: entry.value for entry in retry.result.output.result or []} == {
            "status": "done",
            "note": "ANSWERED-6630",
        }
        assert self._prompts(counter) == [agent_request.prompt]

    def test_a_retry_that_was_never_run_has_no_attempt_no_cause_and_no_result(
        self, counter: Path, agent_request: AgentRequest
    ) -> None:
        retry = AgentRetryFactory(StandInEndingAdapter(counter, "answer"), agent_request).create()
        assert (retry.attempts, retry.cause, retry.result, retry.failed, retry.retried) == (0, None, None, False, False)

    def test_close_is_safe_when_nothing_started(self, counter: Path, agent_request: AgentRequest) -> None:
        retry = AgentRetryFactory(StandInEndingAdapter(counter, "answer"), agent_request).create()
        asyncio.run(retry.close())
        assert retry.current is None

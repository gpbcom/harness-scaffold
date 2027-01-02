from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.engine.orchestrator.run.agent.retry.factory.factory import AgentRetryFactory
from hscaffold.engine.orchestrator.run.agent.retry.retry import AgentRetry
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.worktree.worktree import Worktree
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.engine.orchestrator.run.agent.retry.stand_in_tool import StandInEndingAdapter


class TestAgentRetryFactory:
    def test_it_is_a_runnable_factory(self, counter: Path, agent_request: AgentRequest) -> None:
        assert isinstance(AgentRetryFactory(StandInEndingAdapter(counter, "answer"), agent_request), RunnableFactory)

    def test_create_returns_a_not_started_retry_holding_the_adapter_the_request_and_the_worktree(
        self, counter: Path, agent_request: AgentRequest, worktree: Worktree
    ) -> None:
        adapter = StandInEndingAdapter(counter, "answer")
        retry = AgentRetryFactory(adapter, agent_request, worktree).create()
        assert isinstance(retry, AgentRetry)
        assert (retry.adapter, retry.request, retry.worktree) == (adapter, agent_request, worktree)
        assert (retry.attempts, retry.result, retry.current) == (0, None, None)

    def test_create_returns_a_new_instance_each_call(self, counter: Path, agent_request: AgentRequest) -> None:
        factory = AgentRetryFactory(StandInEndingAdapter(counter, "answer"), agent_request)
        assert factory.create() is not factory.create()

    def test_the_recorder_given_is_the_recorder_of_the_retry_it_creates(
        self, counter: Path, agent_request: AgentRequest, tmp_path: Path
    ) -> None:
        recorder = JournalRecorder(tmp_path / ".git", "T9.99")
        adapter = StandInEndingAdapter(counter, "answer")
        assert AgentRetryFactory(adapter, agent_request, recorder=recorder).create().recorder is recorder

    def test_without_a_recorder_the_retry_it_creates_has_none(self, counter: Path, agent_request: AgentRequest) -> None:
        assert AgentRetryFactory(StandInEndingAdapter(counter, "answer"), agent_request).create().recorder is None

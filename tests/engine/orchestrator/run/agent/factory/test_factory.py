from __future__ import annotations

from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.engine.orchestrator.run.agent.agent import AgentRun
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class TestAgentRunFactory:
    def test_it_is_a_runnable_factory(self, request_in_tmp: AgentRequest) -> None:
        assert isinstance(AgentRunFactory(StandInAiToolAdapter(), request_in_tmp), RunnableFactory)

    def test_create_returns_a_run_holding_the_adapter_and_the_request(self, request_in_tmp: AgentRequest) -> None:
        adapter = StandInAiToolAdapter()
        run = AgentRunFactory(adapter, request_in_tmp).create()
        assert isinstance(run, AgentRun)
        assert (run.adapter, run.request, run.result, run.process) == (adapter, request_in_tmp, None, None)

    def test_create_returns_a_new_instance_each_call(self, request_in_tmp: AgentRequest) -> None:
        factory = AgentRunFactory(StandInAiToolAdapter(), request_in_tmp)
        assert factory.create() is not factory.create()

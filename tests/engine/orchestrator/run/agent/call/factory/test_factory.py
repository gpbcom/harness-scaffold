from __future__ import annotations

import asyncio
from pathlib import Path

from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.call.call import OneShotAgent
from hscaffold.engine.orchestrator.run.agent.call.factory.factory import OneShotAgentFactory
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from tests.engine.orchestrator.run.agent.call.verdict.stand_in_verdict import StandInVerdict
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class TestOneShotAgentFactory:
    def _factory(self, tmp_path: Path) -> OneShotAgentFactory[StandInVerdict]:
        project = tmp_path / "project"
        project.mkdir()
        config = HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": [],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "gemini", "scope": "project"}],
                "modules": {"tickets": True},
            }
        )
        credit = CreditCheck(CreditPolicy(), folder=tmp_path / "credits")
        adapter = StandInAiToolAdapter(script='print(\'{"verdict": "good"}\')')
        return OneShotAgentFactory(
            AgentKind.IMPLEMENTER,
            "T9.19-review",
            "Judge the work.",
            StandInVerdict,
            config,
            project,
            routing=AgentRouting(config, adapters={"gemini": adapter}),
            throttle=MachineThrottle(None, str(project.resolve()), credit=credit, folder=tmp_path / "throttle"),
            credit=credit,
            journal=CallJournal(project, home=tmp_path / "home"),
        )

    def test_create_gives_a_new_call_each_time(self, tmp_path: Path) -> None:
        factory = self._factory(tmp_path)

        first, second = factory.create(), factory.create()

        assert isinstance(first, OneShotAgent)
        assert isinstance(second, OneShotAgent)
        assert first is not second

    def test_each_call_has_the_given_kind_task_and_answer_model(self, tmp_path: Path) -> None:
        factory = self._factory(tmp_path)
        calls = [factory.create(), factory.create()]

        for call in calls:
            asyncio.run(call.execute())

        for call in calls:
            assert call.answer == StandInVerdict(verdict="good")
            assert call.record is not None
            assert call.record.kind == AgentKind.IMPLEMENTER
            assert call.record.task == "T9.19-review"

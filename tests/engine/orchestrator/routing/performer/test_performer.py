from __future__ import annotations

import asyncio
from typing import ClassVar, Dict, List, Optional

import pytest

from hscaffold.engine.orchestrator.pack.kind.performer import StepPerformer
from hscaffold.engine.orchestrator.routing.exception import SERoutingToolMissingError
from hscaffold.engine.orchestrator.routing.performer.performer import RoutedStepPerformer
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolId
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.engine.orchestrator.pack.step.step import WorkflowStep
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from tests.engine.orchestrator.routing.pack.stand_in_first import StandInFirstTool
from tests.engine.orchestrator.routing.pack.stand_in_performer import StandInPerformer
from tests.engine.orchestrator.routing.pack.stand_in_second import StandInSecondTool


class TestRoutedStepPerformer:
    TOOL_NAMES: ClassVar[List[str]] = [tool.value for tool in AiToolId][:2]
    AGENT_STEP: ClassVar[WorkflowStep] = WorkflowStep(
        name="review", kind=StepKind.RUN_AGENT, agent_kind=AgentKind.REVIEWER
    )
    PLAIN_STEP: ClassVar[WorkflowStep] = WorkflowStep(name="start-gate", kind=StepKind.RUN_GATE)

    def _routing(self, with_second_adapter: bool = True) -> AgentRouting:
        first, second = self.TOOL_NAMES
        config = HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": [],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": name, "scope": "project"} for name in self.TOOL_NAMES],
                "orchestrator": {"routing": {"reviewer": second}},
            }
        )
        adapters: Dict[str, AiToolAdapter] = {first: StandInFirstTool()}
        if with_second_adapter:
            adapters[second] = StandInSecondTool()
        return AgentRouting(config, adapters=adapters)

    def _perform(self, performer: RoutedStepPerformer, step: WorkflowStep) -> None:
        asyncio.run(performer.perform(step))

    def test_a_new_performer_is_a_step_performer_that_has_given_no_tool(self) -> None:
        routing = self._routing()
        inner = StandInPerformer()

        performer = RoutedStepPerformer(routing, inner)

        assert isinstance(performer, StepPerformer)
        assert performer.routing is routing
        assert performer.inner is inner
        assert performer.tools == {}

    def test_an_agent_step_is_given_the_routed_tool_and_passed_on_unchanged(self) -> None:
        inner = StandInPerformer()
        performer = RoutedStepPerformer(self._routing(), inner)
        before = self.AGENT_STEP.model_dump()

        self._perform(performer, self.AGENT_STEP)

        assert performer.tools == {"review": self.TOOL_NAMES[1]}
        assert len(inner.steps) == 1
        assert inner.steps[0] is self.AGENT_STEP
        assert self.AGENT_STEP.model_dump() == before

    def test_a_step_with_no_agent_kind_is_only_passed_on_and_gets_no_tool(self) -> None:
        inner = StandInPerformer()
        performer = RoutedStepPerformer(self._routing(), inner)

        self._perform(performer, self.PLAIN_STEP)

        assert inner.steps == [self.PLAIN_STEP]
        assert performer.tools == {}

    @pytest.mark.parametrize("step_name", ["review", "start-gate"])
    def test_with_no_inner_performer_nothing_fails(self, step_name: str) -> None:
        performer = RoutedStepPerformer(self._routing())
        step = self.AGENT_STEP if step_name == "review" else self.PLAIN_STEP
        expected: Optional[str] = self.TOOL_NAMES[1] if step.agent_kind else None

        self._perform(performer, step)

        assert performer.inner is None
        assert performer.tools.get(step_name) == expected

    def test_a_routed_tool_with_no_adapter_is_refused_before_the_step_is_passed_on(self) -> None:
        inner = StandInPerformer()
        performer = RoutedStepPerformer(self._routing(with_second_adapter=False), inner)

        with pytest.raises(SERoutingToolMissingError):
            self._perform(performer, self.AGENT_STEP)

        assert inner.steps == []
        assert performer.tools == {}

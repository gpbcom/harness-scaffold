from __future__ import annotations

import asyncio
from typing import ClassVar, Dict, List, Optional

from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.engine.orchestrator.pack.run.factory.factory import WorkflowPackRunFactory
from hscaffold.engine.orchestrator.routing.performer.performer import RoutedStepPerformer
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.model.core.config.ai.tool.enums import AiToolId
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from tests.engine.orchestrator.routing.pack.stand_in_first import StandInFirstTool
from tests.engine.orchestrator.routing.pack.stand_in_performer import StandInPerformer
from tests.engine.orchestrator.routing.pack.stand_in_second import StandInSecondTool


class TestRoutedDefaultPack:
    TOOL_NAMES: ClassVar[List[str]] = [tool.value for tool in AiToolId][:2]

    def _routing(self, routes: Optional[Dict[str, str]]) -> AgentRouting:
        first, second = self.TOOL_NAMES
        data = {
            "project": {"name": "demo"},
            "languages": [],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": name, "scope": "project"} for name in self.TOOL_NAMES],
        }
        if routes is not None:
            data["orchestrator"] = {"routing": routes}
        adapters = {first: StandInFirstTool(), second: StandInSecondTool()}
        return AgentRouting(HarnessConfig.model_validate(data), adapters=adapters)

    def _run(self, pack: WorkflowPack, performer: RoutedStepPerformer) -> None:
        run = WorkflowPackRunFactory(pack, {kind: performer for kind in pack.kinds()}).create()
        asyncio.run(run.execute())

    def test_each_agent_step_of_the_default_pack_gets_the_tool_of_its_kind(self) -> None:
        first, second = self.TOOL_NAMES
        pack = WorkflowPackFile().read("default")
        performer = RoutedStepPerformer(self._routing({"reviewer": second}), StandInPerformer())

        self._run(pack, performer)

        agent_steps = [step for step in pack.steps if step.agent_kind is not None]
        assert any(step.agent_kind == AgentKind.REVIEWER for step in agent_steps)
        assert any(step.agent_kind != AgentKind.REVIEWER for step in agent_steps)
        assert performer.tools == {
            step.name: second if step.agent_kind == AgentKind.REVIEWER else first for step in agent_steps
        }

    def test_no_step_gets_a_tool_the_routing_does_not_name(self) -> None:
        first, second = self.TOOL_NAMES
        routing = self._routing({"planner": second, "reviewer": second, "explainer": second})
        performer = RoutedStepPerformer(routing, StandInPerformer())

        self._run(WorkflowPackFile().read("default"), performer)

        assert performer.tools
        assert set(performer.tools.values()) == {second}
        assert first not in performer.tools.values()

    def test_with_no_routing_every_agent_step_gets_the_first_tool(self) -> None:
        pack = WorkflowPackFile().read("default")
        performer = RoutedStepPerformer(self._routing(None), StandInPerformer())

        self._run(pack, performer)

        assert performer.tools == {step.name: self.TOOL_NAMES[0] for step in pack.steps if step.agent_kind}

    def test_a_routed_run_hands_on_every_step_and_changes_no_control_of_the_pack(self) -> None:
        pack = WorkflowPackFile().read("default")
        before = pack.model_dump()
        inner = StandInPerformer()
        performer = RoutedStepPerformer(self._routing({"reviewer": self.TOOL_NAMES[1]}), inner)

        self._run(pack, performer)

        assert inner.steps == pack.steps
        assert pack.model_dump() == before
        assert WorkflowPackFile().read("default").model_dump() == before

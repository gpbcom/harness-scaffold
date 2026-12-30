from __future__ import annotations

from typing import List, Set

from hscaffold.core.agent.pack.pack import AgentPackFile
from hscaffold.engine.orchestrator.pack.check.check import WorkflowPackCheck
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.module.ticket.plan.arrangement.arrangement import PlanArrangement


class TestKind:
    def _callable_kinds(self) -> Set[AgentKind]:
        packs = WorkflowPackFile()
        run = {
            step.agent_kind
            for name in packs.names()
            for step in packs.read(name).steps
            if step.kind is StepKind.RUN_AGENT and step.agent_kind is not None
        }
        return run | {AgentKind(agent) for agent in PlanArrangement.AGENT_ROLES}

    def test_the_default_pack_holds_exactly_the_kinds_a_workflow_or_a_plan_can_call(self) -> None:
        kinds: List[AgentKind] = AgentPackFile().read().kinds

        assert sorted(kinds) == sorted(self._callable_kinds())

    def test_each_kind_of_the_default_pack_runs_on_the_tier_of_the_agent_kinds(self) -> None:
        builder = AgentRunRequestBuilder()

        different = [
            definition.kind.value
            for definition in AgentPackFile().read().agents
            if definition.tier is not builder.tier_for(definition.kind)
        ]

        assert different == []

    def test_the_default_pack_names_no_provider_tool_or_model(self) -> None:
        check = WorkflowPackCheck()

        named = [
            f"{definition.kind.value} names {finding.word} on line {finding.line}"
            for definition in AgentPackFile().read().agents
            for text in (definition.description, definition.handoff, definition.instructions)
            for finding in check.findings(definition.kind.value, text)
        ]

        assert named == []

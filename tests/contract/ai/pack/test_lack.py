from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.pack.check.exception import SEWorkflowPackCheckHeadlessMissing
from hscaffold.engine.orchestrator.pack.run.factory.factory import WorkflowPackRunFactory
from hscaffold.extension.adapter.ai.common.md import AgentsMdAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from tests.contract.ai.pack.fake.performer import StandInStepPerformer


class TestPackLack:
    def _pack(self) -> WorkflowPack:
        return WorkflowPack.model_validate(
            {
                "name": "needy",
                "version": "1",
                "engine": ">=0.1",
                "steps": [
                    {
                        "name": "plan",
                        "kind": "run-agent",
                        "agent-kind": "planner",
                        "capabilities": ["headless", "structured-output", "hooks"],
                    },
                    {"name": "check", "kind": "run-gate"},
                    {"name": "code-review", "kind": "stop-for-person"},
                    {"name": "finish", "kind": "commit-and-publish"},
                ],
            }
        )

    def test_the_lacks_are_exactly_the_needed_capabilities_the_adapter_misses(
        self, adapter_name: str, stand_in_adapter: Callable[[str], AiToolAdapter], worktree_folder: Path
    ) -> None:
        pack = self._pack()
        adapter = stand_in_adapter(adapter_name)
        performer = StandInStepPerformer(adapter, worktree_folder)
        run = WorkflowPackRunFactory(pack, {kind: performer for kind in StepKind}, adapter).create()
        needed = {AdapterCapability.HEADLESS, AdapterCapability.STRUCTURED_OUTPUT, AdapterCapability.HOOKS}

        asyncio.run(run.execute())

        assert sorted(lack.capability.value for lack in run.lacks) == sorted(
            capability.value for capability in needed - adapter.CAPABILITIES
        )
        assert run.done == [step.name for step in pack.steps]

    def test_a_lacking_headless_mode_stops_the_pack_before_any_step(
        self, record_path: Path, worktree_folder: Path
    ) -> None:
        adapter = AgentsMdAdapter()
        performer = StandInStepPerformer(adapter, worktree_folder)
        run = WorkflowPackRunFactory(self._pack(), {kind: performer for kind in StepKind}, adapter).create()

        with pytest.raises(SEWorkflowPackCheckHeadlessMissing):
            asyncio.run(run.execute())

        assert run.done == []
        assert performer.results == []
        assert not record_path.exists()

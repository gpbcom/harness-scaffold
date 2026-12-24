from __future__ import annotations

from typing import Dict, List

from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.engine.orchestrator.pack.run.factory.factory import WorkflowPackRunFactory
from hscaffold.engine.orchestrator.pack.run.run import WorkflowPackRun
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from tests.engine.orchestrator.pack.run.stand_in_performer import StandInPerformer


class TestWorkflowPackRunFactory:
    PACK = {
        "name": "tiny",
        "version": "1",
        "engine": ">=0.1",
        "steps": [
            {"name": "checks", "kind": "run-gate"},
            {"name": "code-review", "kind": "stop-for-person"},
            {"name": "finish", "kind": "commit-and-publish"},
        ],
    }

    def _performers(self, performed: List[str]) -> Dict[StepKind, StandInPerformer]:
        kinds = [StepKind.RUN_GATE, StepKind.STOP_FOR_PERSON, StepKind.COMMIT_AND_PUBLISH]
        return {kind: StandInPerformer(performed) for kind in kinds}

    def test_each_call_creates_a_new_run_with_the_pack_and_the_performers_given(self) -> None:
        pack = WorkflowPack.model_validate(self.PACK)
        performers = self._performers([])
        factory = WorkflowPackRunFactory(pack, performers)

        first = factory.create()
        second = factory.create()

        assert isinstance(factory, RunnableFactory)
        assert isinstance(first, WorkflowPackRun)
        assert isinstance(second, WorkflowPackRun)
        assert first is not second
        assert first.pack is pack
        assert second.pack is pack
        assert first.performers == performers
        assert second.performers == performers

    def test_a_created_run_is_not_initialised(self) -> None:
        performed: List[str] = []
        pack = WorkflowPack.model_validate(self.PACK)

        run = WorkflowPackRunFactory(pack, {}).create()
        ready = WorkflowPackRunFactory(pack, self._performers(performed)).create()

        assert run.done == []
        assert ready.done == []
        assert performed == []

    def test_each_created_run_is_given_the_adapter_of_the_factory(self) -> None:
        pack = WorkflowPack.model_validate(self.PACK)
        adapter = ClaudeCodeAdapter()
        factory = WorkflowPackRunFactory(pack, self._performers([]), adapter)

        first = factory.create()
        second = factory.create()

        assert factory.adapter is adapter
        assert first.adapter is adapter
        assert second.adapter is adapter

    def test_a_factory_without_an_adapter_creates_runs_without_one(self) -> None:
        pack = WorkflowPack.model_validate(self.PACK)
        factory = WorkflowPackRunFactory(pack, self._performers([]))

        run = factory.create()

        assert factory.adapter is None
        assert run.adapter is None

from __future__ import annotations

import asyncio
from typing import Dict, List, Optional

import pytest

from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.engine.orchestrator.pack.exception import SEWorkflowPackStepUnperformed
from hscaffold.engine.orchestrator.pack.run.run import WorkflowPackRun
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from tests.engine.orchestrator.pack.run.stand_in_performer import StandInPerformer


class TestWorkflowPackRun:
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
    NAMES = ["checks", "code-review", "finish"]
    KINDS = [StepKind.RUN_GATE, StepKind.STOP_FOR_PERSON, StepKind.COMMIT_AND_PUBLISH]

    def _performers(self, performed: List[str], failing: Optional[str] = None) -> Dict[StepKind, StandInPerformer]:
        return {kind: StandInPerformer(performed, failing) for kind in self.KINDS}

    def _run(self, performers: Dict[StepKind, StandInPerformer]) -> WorkflowPackRun:
        return WorkflowPackRun(WorkflowPack.model_validate(self.PACK), performers)

    def test_a_new_run_is_an_async_runnable_that_has_done_nothing(self) -> None:
        pack = WorkflowPack.model_validate(self.PACK)

        run = WorkflowPackRun(pack, self._performers([]))

        assert isinstance(run, AsyncRunnable)
        assert run.pack is pack
        assert run.done == []

    def test_the_run_keeps_its_own_copy_of_the_performers(self) -> None:
        performers = self._performers([])
        run = self._run(performers)

        performers.clear()

        assert list(run.performers) == self.KINDS

    def test_every_step_is_performed_in_order_by_the_performer_of_its_kind(self) -> None:
        performed: List[str] = []
        performers = self._performers(performed)
        run = self._run(performers)

        asyncio.run(run.execute())

        assert performed == self.NAMES
        assert run.done == self.NAMES
        assert [performers[kind].steps for kind in self.KINDS] == [[name] for name in self.NAMES]

    @pytest.mark.parametrize("missing", KINDS)
    def test_a_step_kind_without_a_performer_is_refused_before_anything_is_performed(self, missing: StepKind) -> None:
        performed: List[str] = []
        performers = self._performers(performed)
        del performers[missing]
        run = self._run(performers)

        with pytest.raises(SEWorkflowPackStepUnperformed, match=missing.value):
            asyncio.run(run.execute())

        assert performed == []
        assert run.done == []

    def test_the_refusal_names_the_first_kind_without_a_performer(self) -> None:
        run = self._run({})
        first, *others = run.pack.kinds()

        with pytest.raises(SEWorkflowPackStepUnperformed) as raised:
            asyncio.run(run.execute())

        assert first.value in str(raised.value)
        assert not [kind for kind in others if kind.value in str(raised.value)]

    @pytest.mark.parametrize(
        ("failing", "done"),
        [("checks", []), ("code-review", ["checks"]), ("finish", ["checks", "code-review"])],
    )
    def test_a_failing_performer_stops_the_run(self, failing: str, done: List[str]) -> None:
        performed: List[str] = []
        run = self._run(self._performers(performed, failing))

        with pytest.raises(RuntimeError, match=f"Step {failing} failed"):
            asyncio.run(run.execute())

        assert performed == done
        assert run.done == done

    def test_closing_after_a_failed_initialise_raises_nothing(self) -> None:
        run = self._run({})

        with pytest.raises(SEWorkflowPackStepUnperformed):
            asyncio.run(run.initialize())
        asyncio.run(run.close())

        assert run.done == []

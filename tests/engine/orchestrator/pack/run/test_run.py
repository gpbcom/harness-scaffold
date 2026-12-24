from __future__ import annotations

import asyncio
from typing import Dict, List, Optional, Type

import pytest

from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.engine.orchestrator.pack.check.exception import SEWorkflowPackCheckHeadlessMissing
from hscaffold.engine.orchestrator.pack.exception import SEWorkflowPackStepUnperformed
from hscaffold.engine.orchestrator.pack.run.run import WorkflowPackRun
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.common.md import AgentsMdAdapter
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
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
    AGENT_NAMES = ["plan", *NAMES]
    AGENT_KINDS = [StepKind.RUN_AGENT, *KINDS]

    def _performers(self, performed: List[str], failing: Optional[str] = None) -> Dict[StepKind, StandInPerformer]:
        return {kind: StandInPerformer(performed, failing) for kind in self.KINDS}

    def _run(self, performers: Dict[StepKind, StandInPerformer]) -> WorkflowPackRun:
        return WorkflowPackRun(WorkflowPack.model_validate(self.PACK), performers)

    def _agent_run(
        self, performed: List[str], capabilities: List[str], adapter: Optional[AiToolAdapter] = None
    ) -> WorkflowPackRun:
        agent = {"name": "plan", "kind": "run-agent", "agent-kind": "planner", "capabilities": capabilities}
        pack = WorkflowPack.model_validate({**self.PACK, "steps": [agent, *self.PACK["steps"]]})
        performers = {kind: StandInPerformer(performed) for kind in self.AGENT_KINDS}
        return WorkflowPackRun(pack, performers, adapter)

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

    def test_a_run_without_an_adapter_checks_no_capability(self) -> None:
        performed: List[str] = []
        run = self._agent_run(performed, ["headless", "structured-output"])

        asyncio.run(run.execute())

        assert run.adapter is None
        assert run.lacks == []
        assert performed == self.AGENT_NAMES

    def test_a_run_has_no_lack_before_it_is_initialised(self) -> None:
        adapter = GeminiAdapter()

        run = self._agent_run([], ["structured-output"], adapter)

        assert run.adapter is adapter
        assert run.lacks == []

    @pytest.mark.parametrize(
        ("adapter_class", "capabilities"),
        [
            (ClaudeCodeAdapter, ["headless", "structured-output", "hooks"]),
            (GeminiAdapter, ["headless", "hooks"]),
            (AgentsMdAdapter, ["skills"]),
        ],
    )
    def test_a_tool_with_every_needed_capability_performs_every_step_with_no_lack(
        self, adapter_class: Type[AiToolAdapter], capabilities: List[str]
    ) -> None:
        performed: List[str] = []
        run = self._agent_run(performed, capabilities, adapter_class())

        asyncio.run(run.execute())

        assert run.lacks == []
        assert performed == self.AGENT_NAMES
        assert run.done == self.AGENT_NAMES

    def test_a_lacking_structured_output_is_reported_and_every_step_is_still_performed(self) -> None:
        performed: List[str] = []
        run = self._agent_run(performed, ["headless", "structured-output"], GeminiAdapter())

        asyncio.run(run.execute())

        assert [lack.capability for lack in run.lacks] == [AdapterCapability.STRUCTURED_OUTPUT]
        assert performed == self.AGENT_NAMES
        assert run.done == self.AGENT_NAMES

    def test_a_lacking_headless_stops_the_run_before_any_step(self) -> None:
        performed: List[str] = []
        run = self._agent_run(performed, ["headless"], AgentsMdAdapter())

        with pytest.raises(SEWorkflowPackCheckHeadlessMissing):
            asyncio.run(run.execute())

        assert performed == []
        assert run.done == []

    def test_a_kind_without_a_performer_is_refused_before_the_capabilities_are_checked(self) -> None:
        performed: List[str] = []
        run = self._agent_run(performed, ["headless"], AgentsMdAdapter())
        del run.performers[StepKind.RUN_GATE]

        with pytest.raises(SEWorkflowPackStepUnperformed, match=StepKind.RUN_GATE.value):
            asyncio.run(run.execute())

        assert performed == []
        assert run.done == []

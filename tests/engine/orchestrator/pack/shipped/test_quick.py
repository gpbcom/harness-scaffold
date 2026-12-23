from __future__ import annotations

# Standard library imports
import asyncio
from typing import List

# First-party imports
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.engine.orchestrator.pack.run.run import WorkflowPackRun
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.engine.orchestrator.pack.step.step import WorkflowStep
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier
from hscaffold.model.extension.catalog.enums import ReasoningLevel
from tests.engine.orchestrator.pack.default.stand_in_recorder import StandInRecorder


class TestQuickPack:
    def test_the_shipped_pack_is_named_quick_and_runs_on_this_engine(self) -> None:
        pack = WorkflowPackFile().read("quick")

        assert (pack.name, pack.version, pack.engine) == ("quick", "1", ">=0.1")

    def test_the_shipped_pack_holds_the_quick_flow_step_by_step(self) -> None:
        pack = WorkflowPackFile().read("quick")

        assert pack.steps == [
            WorkflowStep(
                name="plan",
                kind=StepKind.RUN_AGENT,
                agent_kind=AgentKind.PLANNER,
                tier=AgentTier.STRONG,
                reasoning=ReasoningLevel.HIGH,
                max_turns=40,
            ),
            WorkflowStep(name="plan-approval", kind=StepKind.STOP_FOR_PERSON),
            WorkflowStep(name="start-gate", kind=StepKind.RUN_GATE),
            WorkflowStep(
                name="implement",
                kind=StepKind.RUN_AGENT,
                agent_kind=AgentKind.IMPLEMENTER,
                max_agents=1,
                tests_first=True,
            ),
            WorkflowStep(name="integrate", kind=StepKind.INTEGRATE_HANDOFFS),
            WorkflowStep(name="done-check", kind=StepKind.RUN_GATE, rounds=2),
            WorkflowStep(name="code-review", kind=StepKind.STOP_FOR_PERSON),
            WorkflowStep(name="finish", kind=StepKind.COMMIT_AND_PUBLISH),
        ]

    def test_one_implementing_agent_writes_the_tests_and_the_code_then_the_project_s_checks_run(self) -> None:
        recorder = StandInRecorder()
        run = WorkflowPackRun(WorkflowPackFile().read("quick"), {kind: recorder for kind in StepKind})

        asyncio.run(run.execute())

        implementing = [(index, step) for index, step in enumerate(recorder.steps) if step[2] is AgentKind.IMPLEMENTER]
        assert len(implementing) == 1
        index, step = implementing[0]
        assert (step[6], step[8]) == (1, True)
        assert StepKind.RUN_GATE in [later[0] for later in recorder.steps[index + 1 :]]

    def test_the_person_approves_the_plan_before_the_work_starts(self) -> None:
        recorder = StandInRecorder()
        run = WorkflowPackRun(WorkflowPackFile().read("quick"), {kind: recorder for kind in StepKind})

        asyncio.run(run.execute())

        plan = [step[2] for step in recorder.steps].index(AgentKind.PLANNER)
        work = [step[2] for step in recorder.steps].index(AgentKind.IMPLEMENTER)
        kinds: List[StepKind] = [step[0] for step in recorder.steps]
        assert StepKind.STOP_FOR_PERSON in kinds[plan + 1 : work]

    def test_the_person_reviews_the_code_right_before_the_one_commit(self) -> None:
        recorder = StandInRecorder()
        run = WorkflowPackRun(WorkflowPackFile().read("quick"), {kind: recorder for kind in StepKind})

        asyncio.run(run.execute())

        kinds: List[StepKind] = [step[0] for step in recorder.steps]
        assert kinds.count(StepKind.COMMIT_AND_PUBLISH) == 1
        assert kinds[kinds.index(StepKind.COMMIT_AND_PUBLISH) - 1] is StepKind.STOP_FOR_PERSON

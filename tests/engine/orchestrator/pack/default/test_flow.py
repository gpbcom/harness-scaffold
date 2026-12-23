from __future__ import annotations

# First-party imports
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.engine.orchestrator.pack.step.step import WorkflowStep
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier
from hscaffold.model.extension.catalog.enums import ReasoningLevel


class TestDefaultFlow:
    def test_the_shipped_pack_is_named_default_and_runs_on_this_engine(self) -> None:
        pack = WorkflowPackFile().read("default")

        assert (pack.name, pack.version, pack.engine) == ("default", "1", ">=0.1")

    def test_the_shipped_pack_holds_today_s_flow_step_by_step(self) -> None:
        pack = WorkflowPackFile().read("default")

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
            WorkflowStep(name="waves", kind=StepKind.RUN_AGENT, max_agents=8, tests_first=True),
            WorkflowStep(name="integrate", kind=StepKind.INTEGRATE_HANDOFFS),
            WorkflowStep(name="done-check", kind=StepKind.RUN_GATE, rounds=2),
            WorkflowStep(
                name="review",
                kind=StepKind.RUN_AGENT,
                agent_kind=AgentKind.REVIEWER,
                tier=AgentTier.STRONG,
                rounds=2,
            ),
            WorkflowStep(name="explain", kind=StepKind.RUN_AGENT, agent_kind=AgentKind.EXPLAINER, tier=AgentTier.MID),
            WorkflowStep(name="code-review", kind=StepKind.STOP_FOR_PERSON),
            WorkflowStep(name="finish", kind=StepKind.COMMIT_AND_PUBLISH),
        ]

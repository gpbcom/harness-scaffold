from __future__ import annotations

# Standard library imports
import asyncio

# First-party imports
from hscaffold.engine.orchestrator.pack.choice.choice import WorkflowPackChoice
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.engine.orchestrator.pack.run.run import WorkflowPackRun
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.extension.catalog.enums import ReasoningLevel
from hscaffold.module.ticket.review.review import TicketReview
from tests.engine.orchestrator.pack.default.stand_in_recorder import StandInRecorder


class TestDefaultParity:
    def test_the_default_pack_runs_the_steps_order_and_limits_of_a_run_without_packs(self) -> None:
        tiers = {kind: AgentRunRequestBuilder().tier_for(kind) for kind in AgentKind}
        max_agents = OrchestratorConfig().max_agents
        review_rounds = TicketReview.FIX_ROUNDS_MAX
        # No constant of today's ticket code holds these three: FL-F5-02 and REQ-T06-14 state them.
        done_check_rounds = 2
        planner_reasoning = ReasoningLevel.HIGH
        planner_turns = 40
        today = [
            (
                StepKind.RUN_AGENT,
                "plan",
                AgentKind.PLANNER,
                tiers[AgentKind.PLANNER],
                planner_reasoning,
                planner_turns,
                None,
                None,
                False,
            ),
            (StepKind.STOP_FOR_PERSON, "plan-approval", None, None, None, None, None, None, False),
            (StepKind.RUN_GATE, "start-gate", None, None, None, None, None, None, False),
            (StepKind.RUN_AGENT, "waves", None, None, None, None, max_agents, None, True),
            (StepKind.INTEGRATE_HANDOFFS, "integrate", None, None, None, None, None, None, False),
            (StepKind.RUN_GATE, "done-check", None, None, None, None, None, done_check_rounds, False),
            (
                StepKind.RUN_AGENT,
                "review",
                AgentKind.REVIEWER,
                tiers[AgentKind.REVIEWER],
                None,
                None,
                None,
                review_rounds,
                False,
            ),
            (
                StepKind.RUN_AGENT,
                "explain",
                AgentKind.EXPLAINER,
                tiers[AgentKind.EXPLAINER],
                None,
                None,
                None,
                None,
                False,
            ),
            (StepKind.STOP_FOR_PERSON, "code-review", None, None, None, None, None, None, False),
            (StepKind.COMMIT_AND_PUBLISH, "finish", None, None, None, None, None, None, False),
        ]
        recorder = StandInRecorder()
        run = WorkflowPackRun(WorkflowPackFile().read("default"), {kind: recorder for kind in StepKind})

        asyncio.run(run.execute())

        assert recorder.steps == today

    def test_a_project_that_chooses_no_workflow_runs_the_default_pack(self) -> None:
        assert WorkflowPackChoice().choose(None) == WorkflowPackFile().read("default")

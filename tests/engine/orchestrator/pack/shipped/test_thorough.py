from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.model.engine.orchestrator.pack.step.step import WorkflowStep
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier
from hscaffold.model.extension.catalog.enums import ReasoningLevel


class TestThoroughPack:
    def test_the_shipped_pack_is_named_thorough_and_runs_on_this_engine(self) -> None:
        pack = WorkflowPackFile().read("thorough")

        assert (pack.name, pack.version, pack.engine) == ("thorough", "1", ">=0.1")

    def test_the_shipped_pack_holds_the_thorough_flow_step_by_step(self) -> None:
        pack = WorkflowPackFile().read("thorough")

        plan = WorkflowStep(
            name="plan",
            kind=StepKind.RUN_AGENT,
            agent_kind=AgentKind.PLANNER,
            tier=AgentTier.STRONG,
            reasoning=ReasoningLevel.HIGH,
            max_turns=40,
        )
        reviews = [
            WorkflowStep(
                name=f"review-{lens}",
                kind=StepKind.RUN_AGENT,
                agent_kind=AgentKind.REVIEWER,
                tier=AgentTier.STRONG,
                rounds=3,
            )
            for lens in ("specifications", "tests", "security", "performance", "readability")
        ]
        assert pack.steps == [
            plan,
            plan.model_copy(update={"name": "plan-reading"}),
            WorkflowStep(name="plan-approval", kind=StepKind.STOP_FOR_PERSON),
            WorkflowStep(name="start-gate", kind=StepKind.RUN_GATE),
            WorkflowStep(name="waves", kind=StepKind.RUN_AGENT, max_agents=8, tests_first=True),
            WorkflowStep(name="integrate", kind=StepKind.INTEGRATE_HANDOFFS),
            WorkflowStep(name="done-check", kind=StepKind.RUN_GATE, rounds=3),
            *reviews,
            WorkflowStep(name="explain", kind=StepKind.RUN_AGENT, agent_kind=AgentKind.EXPLAINER, tier=AgentTier.MID),
            WorkflowStep(name="code-review", kind=StepKind.STOP_FOR_PERSON),
            WorkflowStep(name="finish", kind=StepKind.COMMIT_AND_PUBLISH),
        ]

    def test_it_keeps_every_step_of_default_in_order_with_the_review_split_into_lenses(self) -> None:
        default: List[str] = [step.name for step in WorkflowPackFile().read("default").steps]
        thorough: List[str] = [step.name for step in WorkflowPackFile().read("thorough").steps]

        review = default.index("review")
        lenses = [f"review-{lens}" for lens in ("specifications", "tests", "security", "performance", "readability")]
        expected = default[:review] + lenses + default[review + 1 :]
        assert [name for name in thorough if name in expected] == expected

    def test_a_second_planner_reads_the_plan_before_the_person_approves_it(self) -> None:
        steps = WorkflowPackFile().read("thorough").steps

        names: List[str] = [step.name for step in steps]
        assert names.index("plan") < names.index("plan-reading") < names.index("plan-approval")
        assert [step.name for step in steps if step.agent_kind is AgentKind.PLANNER] == ["plan", "plan-reading"]

    @pytest.mark.parametrize(
        ("name", "default_name"),
        [
            ("done-check", "done-check"),
            ("review-specifications", "review"),
            ("review-tests", "review"),
            ("review-security", "review"),
            ("review-performance", "review"),
            ("review-readability", "review"),
        ],
    )
    def test_a_third_fix_round_is_added_to_default(self, name: str, default_name: str) -> None:
        thorough = {step.name: step for step in WorkflowPackFile().read("thorough").steps}
        default = {step.name: step for step in WorkflowPackFile().read("default").steps}

        assert (thorough[name].rounds, default[default_name].rounds) == (3, 2)

    @pytest.mark.parametrize("lens", ["specifications", "tests", "security", "performance", "readability"])
    def test_each_review_lens_is_a_reviewer_with_no_write_tool(self, lens: str) -> None:
        steps = {step.name: step for step in WorkflowPackFile().read("thorough").steps}

        step = steps[f"review-{lens}"]
        assert (step.kind, step.agent_kind) == (StepKind.RUN_AGENT, AgentKind.REVIEWER)
        assert set(step.tools).isdisjoint(WorkflowPack.WRITE_TOOLS)

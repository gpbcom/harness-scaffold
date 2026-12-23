from __future__ import annotations

# Standard library imports
from typing import List, Optional, Tuple

# First-party imports
from hscaffold.engine.orchestrator.pack.kind.performer import StepPerformer
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.engine.orchestrator.pack.step.step import WorkflowStep
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier
from hscaffold.model.extension.catalog.enums import ReasoningLevel


class StandInRecorder(StepPerformer):
    def __init__(self) -> None:
        self.steps: List[
            Tuple[
                StepKind,
                str,
                Optional[AgentKind],
                Optional[AgentTier],
                Optional[ReasoningLevel],
                Optional[int],
                Optional[int],
                Optional[int],
                bool,
            ]
        ] = []

    async def perform(self, step: WorkflowStep) -> None:
        self.steps.append(
            (
                step.kind,
                step.name,
                step.agent_kind,
                step.tier,
                step.reasoning,
                step.max_turns,
                step.max_agents,
                step.rounds,
                step.tests_first,
            )
        )

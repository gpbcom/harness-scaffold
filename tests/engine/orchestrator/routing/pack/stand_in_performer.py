from __future__ import annotations

# Standard library imports
from typing import List

# First-party imports
from hscaffold.engine.orchestrator.pack.kind.performer import StepPerformer
from hscaffold.model.engine.orchestrator.pack.step.step import WorkflowStep


class StandInPerformer(StepPerformer):
    """A performer that records each step it is given instead of doing it.

    Attributes:
        steps (List[WorkflowStep]): The steps it was given, in order.
    """

    def __init__(self) -> None:
        self.steps: List[WorkflowStep] = []

    ############################
    # Publicly Exposed Methods #
    ############################

    async def perform(self, step: WorkflowStep) -> None:
        self.steps.append(step)

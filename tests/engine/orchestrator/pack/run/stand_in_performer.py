from __future__ import annotations

# Standard library imports
from typing import List, Optional

# First-party imports
from hscaffold.engine.orchestrator.pack.kind.performer import StepPerformer
from hscaffold.model.engine.orchestrator.pack.step.step import WorkflowStep


class StandInPerformer(StepPerformer):
    """A performer that records each step it performs instead of doing it.

    Attributes:
        performed (List[str]): The names of the steps performed by every performer sharing the list, in order.
        steps (List[str]): The names of the steps this performer performed, in order.
        failing (Optional[str]): The name of the step it raises ``RuntimeError`` on, if any.
    """

    def __init__(self, performed: List[str], failing: Optional[str] = None) -> None:
        self.performed = performed
        self.steps: List[str] = []
        self.failing = failing

    ############################
    # Publicly Exposed Methods #
    ############################

    async def perform(self, step: WorkflowStep) -> None:
        if step.name == self.failing:
            raise RuntimeError(f"Step {step.name} failed.")
        self.performed.append(step.name)
        self.steps.append(step.name)

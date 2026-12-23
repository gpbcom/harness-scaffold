from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod

# First-party imports
from hscaffold.model.engine.orchestrator.pack.step.step import WorkflowStep


class StepPerformer(ABC):
    """What performs the steps of one kind for a pack run."""

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    async def perform(self, step: WorkflowStep) -> None:
        """Perform one step.

        Args:
            step (WorkflowStep): The step to perform.
        """

from __future__ import annotations

# Standard library imports
from abc import abstractmethod
from pathlib import Path

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.model.module.setup.step.step import SetupStep
from hscaffold.module.setup.generation.step.run.run import StepRun


class StepRunFactory(RunnableFactory[StepRun]):
    """Abstract factory that builds the run of one setup step.

    Notes:
        - ``for_step`` gives a factory bound to one step, whose ``create()`` takes no argument.
        - The sequence of the setup asks one bound factory per step: ``factory.for_step(step, root).create()``.
    """

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    def for_step(self, step: SetupStep, project_root: Path) -> StepRunFactory:
        """Give a factory bound to one step.

        Args:
            step (SetupStep): The step to perform.
            project_root (Path): The project folder.

        Returns:
            StepRunFactory: A factory whose ``create()`` builds the run of that step.
        """

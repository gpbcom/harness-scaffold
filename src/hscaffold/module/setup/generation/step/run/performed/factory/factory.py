from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.model.module.setup.step.step import SetupStep
from hscaffold.module.setup.exception import SESetupStepUnboundError
from hscaffold.module.setup.generation.step.performer.performer import StepPerformer
from hscaffold.module.setup.generation.step.run.factory.factory import StepRunFactory
from hscaffold.module.setup.generation.step.run.performed.performed import PerformedStep


class PerformedStepFactory(StepRunFactory):
    """Factory that builds the run of one setup step through the performer of the generation.

    Attributes:
        performer (StepPerformer): The performer shared by every step of the generation.
        step (Optional[SetupStep]): The step the factory is bound to, ``None`` until ``for_step``.
        project_root (Optional[Path]): The project folder, ``None`` until ``for_step``.
        logger (Logger): Logger instance.

    Notes:
        - The factory the generation builds is unbound: ``for_step`` gives a bound one, sharing the performer.
    """

    def __init__(
        self,
        performer: StepPerformer,
        step: Optional[SetupStep] = None,
        project_root: Optional[Path] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            performer (StepPerformer): The performer shared by every step of the generation.
            step (Optional[SetupStep]): The step to bind, ``None`` for an unbound factory.
            project_root (Optional[Path]): The project folder, ``None`` for an unbound factory.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.performer = performer
        self.step = step
        self.project_root = project_root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def for_step(self, step: SetupStep, project_root: Path) -> PerformedStepFactory:
        """Give a factory bound to one step, with the same performer.

        Args:
            step (SetupStep): The step to perform.
            project_root (Path): The project folder.

        Returns:
            PerformedStepFactory: A factory whose ``create()`` builds the run of that step.
        """
        self.logger.debug("Binding a factory to step %s.", step.id)
        return PerformedStepFactory(self.performer, step, project_root)

    def create(self) -> PerformedStep:
        """Build the run of the bound step.

        Returns:
            PerformedStep: A new run, not yet initialised.

        Raises:
            SESetupStepUnboundError: If the factory is bound to no step.
        """
        if self.step is None or self.project_root is None:
            self.logger.error("The factory is bound to no setup step.")
            raise SESetupStepUnboundError(
                "The run of a setup step was built before its step was given.",
                "Build it from the factory that for_step gives.",
            )
        self.logger.debug("Creating the run of step %s.", self.step.id)
        return PerformedStep(self.performer, self.step, self.project_root)

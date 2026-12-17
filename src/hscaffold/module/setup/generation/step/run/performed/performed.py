from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.model.module.setup.step.step import SetupStep
from hscaffold.module.setup.generation.step.performer.performer import StepPerformer
from hscaffold.module.setup.generation.step.run.run import StepRun


class PerformedStep(StepRun):
    """The run of one setup step through the performer of the generation.

    Attributes:
        performer (StepPerformer): The performer that does the work of each step and keeps the shared state.
        logger (Logger): Logger instance.

    Notes:
        - The performer is shared by every step of one generation: it counts the files written, keeps the steps
          skipped and the diagnostic of the verify step.
    """

    def __init__(
        self,
        performer: StepPerformer,
        step: SetupStep,
        project_root: Path,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the run of a step.

        Args:
            performer (StepPerformer): The performer of the generation.
            step (SetupStep): The step to perform.
            project_root (Path): The project folder.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(step, project_root)
        self.performer = performer
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _perform(self) -> Optional[str]:
        """Perform the step through the performer.

        Returns:
            Optional[str]: ``None`` when the step is done, or the reason when it is skipped.

        Raises:
            SEException: If the step fails.
        """
        self.logger.debug("Performing step %s.", self.step.id)
        return await self.performer.perform(self.step, self.project_root)

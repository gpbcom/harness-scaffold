from __future__ import annotations

# Standard library imports
from abc import abstractmethod
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.model.module.setup.step.step import SetupStep


class StepRun(AsyncRunnable):
    """The run of one setup step, which the generation of the project implements.

    Attributes:
        step (SetupStep): The step to perform.
        project_root (Path): The project folder.
        reason (Optional[str]): ``None`` when the step is done, or the reason when it does not apply and is skipped.
        logger (Logger): Logger instance.

    Notes:
        - One run is built per step, by a ``StepRunFactory`` bound to that step.
        - A subclass writes the work of the step in ``_perform``: ``run`` keeps what it returns in ``reason``.
        - ``execute`` raises the ``SEException`` of a failed step, and ``reason`` is read once it has returned.
        - Every file is written through ``AtomicWrite.write``, so that it is whole or absent.
    """

    def __init__(self, step: SetupStep, project_root: Path, logger: Optional[Logger] = None) -> None:
        """Create the run of a step.

        Args:
            step (SetupStep): The step to perform.
            project_root (Path): The project folder.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.step = step
        self.project_root = project_root
        self.reason: Optional[str] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    @abstractmethod
    async def _perform(self) -> Optional[str]:
        """Do the work of the step.

        Returns:
            Optional[str]: ``None`` when the step is done, or the reason when it does not apply and is skipped.

        Raises:
            SEException: If the step fails.
        """

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Forget the outcome of an earlier run."""
        self.reason = None
        self.logger.debug("Ready to run step %s.", self.step.id)

    async def run(self) -> None:
        """Do the work of the step and keep the reason it was skipped, if it was.

        Raises:
            SEException: If the step fails.
        """
        self.reason = await self._perform()
        self.logger.debug("Step %s ended, skipped: %s.", self.step.id, self.reason is not None)

    async def close(self) -> None:
        """Release nothing: what the step wrote stays, and its outcome is in ``reason``."""
        self.logger.debug("Closed the run of step %s.", self.step.id)

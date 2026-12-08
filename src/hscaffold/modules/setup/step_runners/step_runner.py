from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.models.setup.steps.step import SetupStep


class SetupStepRunner(ABC):
    """The work of one setup step, which the generation of the project implements."""

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    def perform(self, step: SetupStep, project_root: Path) -> Optional[str]:
        """Write every file of a step.

        Args:
            step (SetupStep): The step to perform.
            project_root (Path): The project folder.

        Returns:
            Optional[str]: ``None`` when the step is done, or the reason when it does not apply and is skipped.

        Raises:
            SEException: If the step fails.

        Notes:
            - Every file is written through ``AtomicWrite.write``, so that it is whole or absent.
        """

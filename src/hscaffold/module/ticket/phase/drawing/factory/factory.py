from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional, Sequence

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.module.ticket.phase.drawing.drawing import PhaseGraphDrawing


class PhaseGraphDrawingFactory(RunnableFactory[PhaseGraphDrawing]):
    """Factory that builds the drawing of the code graphs of a phase.

    Attributes:
        root (Path): The main checkout.
        phase (str): The phase that ended, such as ``P5``.
        development_branch (str): The branch the graphs are drawn from.
        command (Optional[Sequence[str]]): The draw command, the default one when ``None``.
        logger (Logger): The logger of the class.
    """

    def __init__(
        self,
        root: Path,
        phase: str,
        development_branch: str,
        command: Optional[Sequence[str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            root (Path): The main checkout.
            phase (str): The phase that ended.
            development_branch (str): The branch the graphs are drawn from.
            command (Optional[Sequence[str]]): The draw command, the default one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.root = root
        self.phase = phase
        self.development_branch = development_branch
        self.command = command
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> PhaseGraphDrawing:
        """Build a new drawing.

        Returns:
            PhaseGraphDrawing: A new drawing, not yet initialised.
        """
        self.logger.debug("Creating the drawing of the graphs of %s.", self.phase)
        return PhaseGraphDrawing(self.root, self.phase, self.development_branch, self.command)

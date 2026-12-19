from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.rule.status.line import StatusLine


class StatusLineCommand(LifecycleCommand):
    """Command class of ``hscaffold status-line``, which holds no logic and calls ``StatusLine``.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "status-line"
    HELP: ClassVar[str] = "Print one line with the branch, the tickets running and the board's counts."

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def callback(self) -> Callable[..., None]:
        """Give the method Typer runs for ``hscaffold status-line``.

        Returns:
            Callable[..., None]: The bound ``status_line`` method.
        """
        return self.status_line

    def status_line(self, ctx: typer.Context) -> None:
        """Print the status line.

        Args:
            ctx (typer.Context): Context of the invocation.
        """
        self.logger.debug("Status line.")
        self._leave(ctx, StatusLine().draw(Path.cwd()))

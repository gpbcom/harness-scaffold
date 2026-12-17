from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots


class LifecycleCommand(ABC):
    """Base of the command classes of the lifecycle sub-commands, which hold no logic and call a lifecycle flow.

    Attributes:
        NAME (ClassVar[str]): Name of the sub-command, set by each command.
        HELP (ClassVar[str]): Help of the sub-command, set by each command.
        logger (Logger): Logger of the command.

    Notes:
        - Each command class gives Typer one public method, whose options are its own (``callback``), and calls its
          flow with the roots of the current folder and the home folder (``_roots``).
        - The process leaves with the exit code the flow returns (``_leave``).
    """

    NAME: ClassVar[str]
    HELP: ClassVar[str]

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _roots(self) -> ScopeRoots:
        """Give the root folder of each scope.

        Returns:
            ScopeRoots: The current folder for the project, the home folder for the global scope.
        """
        return ScopeRoots(project=Path.cwd(), home=Path.home())

    def _leave(self, ctx: typer.Context, code: ExitCode) -> None:
        """Leave the sub-command with the exit code of its flow.

        Args:
            ctx (typer.Context): Context of the invocation.
            code (ExitCode): The exit code the flow returned.
        """
        self.logger.info("Leaving %s with exit code %d.", self.NAME, int(code))
        ctx.exit(int(code))

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    def callback(self) -> Callable[..., None]:
        """Give the method Typer runs for the sub-command.

        Returns:
            Callable[..., None]: The bound public method, whose parameters are the sub-command's options.
        """

    def register(self, app: typer.Typer) -> None:
        """Add the sub-command to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        app.command(name=self.NAME, help=self.HELP)(self.callback())
        self.logger.debug("Registered the %s command.", self.NAME)

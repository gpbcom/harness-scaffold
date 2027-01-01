from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.board.babysit.babysit import BoardBabysit


class BabysitCommand(LifecycleCommand):
    """Command class of ``hscaffold board babysit``, which holds no logic.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "babysit"
    HELP: ClassVar[str] = "Run one round that watches the open pull requests, and plan the answers to their comments."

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
        """Give the method Typer runs for ``hscaffold board babysit``.

        Returns:
            Callable[..., None]: The bound ``babysit`` method.
        """
        return self.babysit

    def register(self, app: typer.Typer) -> None:
        """Add the ``babysit`` command to the ``board`` group.

        Args:
            app (typer.Typer): The ``board`` group.
        """
        app.command(name=self.NAME, help=self.HELP)(self.babysit)
        self.logger.debug("Registered the %s command.", self.NAME)

    def babysit(self, ctx: typer.Context) -> None:
        """Run one babysitting round.

        Args:
            ctx (typer.Context): Context of the invocation.
        """
        self.logger.debug("Babysit the pull requests.")
        code = asyncio.run(BoardBabysit(self._roots().project).babysit())
        self._leave(ctx, code)

from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.board.watch.watch import BoardWatch


class WatchCommand(LifecycleCommand):
    """Command class of ``hscaffold board watch``, which holds no logic.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        JSON_HELP (str): Help of the ``--json`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "watch"
    HELP: ClassVar[str] = "Show the status of the open pull requests, and change no watch."
    JSON_HELP: ClassVar[str] = "Print the table as JSON."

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
        """Give the method Typer runs for ``hscaffold board watch``.

        Returns:
            Callable[..., None]: The bound ``watch`` method.
        """
        return self.watch

    def register(self, app: typer.Typer) -> None:
        """Add the ``watch`` command to the ``board`` group.

        Args:
            app (typer.Typer): The ``board`` group.
        """
        app.command(name=self.NAME, help=self.HELP)(self.watch)
        self.logger.debug("Registered the %s command.", self.NAME)

    def watch(
        self,
        ctx: typer.Context,
        as_json: Annotated[bool, typer.Option("--json", help=WatchCommand.JSON_HELP)] = False,
    ) -> None:
        """Print the status of the open pull requests.

        Args:
            ctx (typer.Context): Context of the invocation.
            as_json (bool): Whether to print JSON.
        """
        self.logger.debug("Watch the pull requests, as JSON %s.", as_json)
        code = asyncio.run(BoardWatch(self._roots().project).watch(as_json))
        self._leave(ctx, code)

from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.board.sync.sync import BoardSync


class SyncCommand(LifecycleCommand):
    """Command class of ``hscaffold board sync``, which holds no logic.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        DRY_RUN_HELP (str): Help of the ``--dry-run`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "sync"
    HELP: ClassVar[str] = (
        "Recompute the column of every card from the repository and the tool, and repair those that differ."
    )
    DRY_RUN_HELP: ClassVar[str] = "Print the moves it would make, and make none."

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
        """Give the method Typer runs for ``hscaffold board sync``.

        Returns:
            Callable[..., None]: The bound ``sync`` method.
        """
        return self.sync

    def register(self, app: typer.Typer) -> None:
        """Add the ``sync`` command to the ``board`` group.

        Args:
            app (typer.Typer): The ``board`` group.
        """
        app.command(name=self.NAME, help=self.HELP)(self.sync)
        self.logger.debug("Registered the %s command.", self.NAME)

    def sync(
        self,
        ctx: typer.Context,
        dry_run: Annotated[bool, typer.Option("--dry-run", help=SyncCommand.DRY_RUN_HELP)] = False,
    ) -> None:
        """Bring the board back to what the repository says.

        Args:
            ctx (typer.Context): Context of the invocation.
            dry_run (bool): Whether to print the moves it would make and make none.
        """
        self.logger.debug("Sync the board, dry run %s.", dry_run)
        code = asyncio.run(BoardSync(self._roots().project, dry_run).sync())
        self._leave(ctx, code)

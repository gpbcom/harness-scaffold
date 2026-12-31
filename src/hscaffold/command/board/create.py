from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.board.board.creation.creation import BoardCreation


class CreateCommand(LifecycleCommand):
    """Command class of ``hscaffold board create`` and ``board refresh``, which holds no logic.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        DRY_RUN_HELP (str): Help of the ``--dry-run`` option.
        REFRESH_NAME (str): Name of the ``refresh`` command.
        REFRESH_HELP (str): Help of ``refresh``.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "create"
    HELP: ClassVar[str] = "Create the board of the roadmap on the project-management tool, each item once."
    DRY_RUN_HELP: ClassVar[str] = "Print how many items would be created, and write nothing."
    REFRESH_NAME: ClassVar[str] = "refresh"
    REFRESH_HELP: ClassVar[str] = (
        "Create the new items of the roadmap and update those whose pages changed, keeping what a person added."
    )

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
        """Give the method Typer runs for ``hscaffold board create``.

        Returns:
            Callable[..., None]: The bound ``create`` method.
        """
        return self.create

    def register(self, app: typer.Typer) -> None:
        """Add the ``create`` and ``refresh`` commands to the ``board`` group.

        Args:
            app (typer.Typer): The ``board`` group.
        """
        app.command(name=self.NAME, help=self.HELP)(self.create)
        app.command(name=self.REFRESH_NAME, help=self.REFRESH_HELP)(self.refresh)
        self.logger.debug("Registered the %s and %s commands.", self.NAME, self.REFRESH_NAME)

    def create(
        self,
        ctx: typer.Context,
        dry_run: Annotated[bool, typer.Option("--dry-run", help=CreateCommand.DRY_RUN_HELP)] = False,
    ) -> None:
        """Create the board of the roadmap.

        Args:
            ctx (typer.Context): Context of the invocation.
            dry_run (bool): Whether to print how many items would be created and write nothing.
        """
        self.logger.debug("Create the board, dry run %s.", dry_run)
        code = asyncio.run(BoardCreation(self._roots().project, dry_run).create())
        self._leave(ctx, code)

    def refresh(
        self,
        ctx: typer.Context,
        dry_run: Annotated[bool, typer.Option("--dry-run", help=CreateCommand.DRY_RUN_HELP)] = False,
    ) -> None:
        """Refresh the board after the roadmap changed, which is the same run as ``create``.

        Args:
            ctx (typer.Context): Context of the invocation.
            dry_run (bool): Whether to print how many items would be created or updated and write nothing.
        """
        self.logger.debug("Refresh the board, dry run %s.", dry_run)
        code = asyncio.run(BoardCreation(self._roots().project, dry_run).create())
        self._leave(ctx, code)

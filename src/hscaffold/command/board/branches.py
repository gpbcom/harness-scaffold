from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.board.branch.listing.listing import BranchListing
from hscaffold.module.board.branch.prune.prune import BranchPrune


class BranchesCommand(LifecycleCommand):
    """Command class of ``hscaffold board branches`` and ``board prune``, which holds no logic.

    Attributes:
        NAME (str): Name of the ``branches`` command.
        HELP (str): Help of ``branches``.
        PRUNE_NAME (str): Name of the ``prune`` command.
        PRUNE_HELP (str): Help of ``prune``.
        DRY_RUN_HELP (str): Help of the ``--dry-run`` option.
        REBASE_LIVE_HELP (str): Help of the ``--rebase-live`` option.
        FORCE_HELP (str): Help of the ``--force`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "branches"
    HELP: ClassVar[str] = "Print the verdict of every branch, local and on the host."
    PRUNE_NAME: ClassVar[str] = "prune"
    PRUNE_HELP: ClassVar[str] = "Delete the branches whose verdict allows it, after a backup bundle."
    DRY_RUN_HELP: ClassVar[str] = "Show what would be deleted, write no bundle and delete nothing."
    REBASE_LIVE_HELP: ClassVar[str] = "Rebase the live branches onto the base branch afterwards."
    FORCE_HELP: ClassVar[str] = "Changes no verdict: the main and the development branches are always refused."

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
        """Give the method Typer runs for ``hscaffold board branches``.

        Returns:
            Callable[..., None]: The bound ``branches`` method.
        """
        return self.branches

    def register(self, app: typer.Typer) -> None:
        """Add the ``branches`` and ``prune`` commands to the ``board`` group.

        Args:
            app (typer.Typer): The group.
        """
        app.command(name=self.NAME, help=self.HELP)(self.branches)
        app.command(name=self.PRUNE_NAME, help=self.PRUNE_HELP)(self.prune)
        self.logger.debug("Registered the %s and %s commands.", self.NAME, self.PRUNE_NAME)

    def branches(self, ctx: typer.Context) -> None:
        """Print the verdict of every branch.

        Args:
            ctx (typer.Context): Context of the invocation.
        """
        self.logger.debug("Board branches.")
        code = asyncio.run(BranchListing(self._roots().project).branches())
        self._leave(ctx, code)

    def prune(
        self,
        ctx: typer.Context,
        dry_run: Annotated[bool, typer.Option("--dry-run", help=BranchesCommand.DRY_RUN_HELP)] = False,
        rebase_live: Annotated[bool, typer.Option("--rebase-live", help=BranchesCommand.REBASE_LIVE_HELP)] = False,
        force: Annotated[bool, typer.Option("--force", help=BranchesCommand.FORCE_HELP)] = False,
    ) -> None:
        """Delete the branches whose verdict allows it, after a backup bundle.

        Args:
            ctx (typer.Context): Context of the invocation.
            dry_run (bool): Whether to show what would be deleted and delete nothing.
            rebase_live (bool): Whether to rebase the live branches afterwards.
            force (bool): Whether ``--force`` was given, which changes no verdict.
        """
        self.logger.debug("Board prune, dry run %s, rebase live %s, force %s.", dry_run, rebase_live, force)
        code = asyncio.run(BranchPrune(self._roots().project, dry_run, rebase_live, force).prune())
        self._leave(ctx, code)

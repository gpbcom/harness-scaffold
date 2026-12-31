from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.board.babysit.babysit import BabysitCommand
from hscaffold.command.board.branches import BranchesCommand
from hscaffold.command.board.create import CreateCommand
from hscaffold.command.board.gantt.gantt import GanttCommand
from hscaffold.command.board.publish import PublishCommand
from hscaffold.command.board.release import ReleaseCommand
from hscaffold.command.board.schedule.schedule import ScheduleCommand
from hscaffold.command.board.show.show import ShowCommand
from hscaffold.command.board.sync.sync import SyncCommand
from hscaffold.command.board.watch.watch import WatchCommand
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand


class BoardCommand(LifecycleCommand):
    """Command class of the ``hscaffold board`` group, which holds no logic.

    Attributes:
        NAME (str): Name of the command group.
        HELP (str): Help of the group.
        babysit (BabysitCommand): The command class of ``babysit``.
        branches (BranchesCommand): The command class of ``branches`` and ``prune``.
        create (CreateCommand): The command class of ``create``.
        gantt (GanttCommand): The command class of ``gantt``.
        publish (PublishCommand): The command class of ``publish``.
        release (ReleaseCommand): The command class of the top-level ``release``.
        schedule (ScheduleCommand): The command class of ``schedule``.
        show (ShowCommand): The command class of ``board`` with no sub-command.
        sync (SyncCommand): The command class of ``sync``.
        watch (WatchCommand): The command class of ``watch``.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "board"
    HELP: ClassVar[str] = "Show the board, give each branch its verdict, and delete the ones that are done."

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.branches = BranchesCommand()
        self.create = CreateCommand()
        self.gantt = GanttCommand()
        self.publish = PublishCommand()
        self.release = ReleaseCommand()
        self.sync = SyncCommand()
        self.watch = WatchCommand()
        self.babysit = BabysitCommand()
        self.schedule = ScheduleCommand()
        self.show = ShowCommand()

    ############################
    # Publicly Exposed Methods #
    ############################

    def callback(self) -> Callable[..., None]:
        """Give the method Typer runs for the ``branches`` command.

        Returns:
            Callable[..., None]: The callback of the branches command.
        """
        return self.branches.callback()

    def register(self, app: typer.Typer) -> None:
        """Add the ``board`` group to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        self.release.register(app)
        group = typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=False)
        self.show.register(group)
        self.branches.register(group)
        self.create.register(group)
        self.gantt.register(group)
        self.publish.register(group)
        self.sync.register(group)
        self.watch.register(group)
        self.babysit.register(group)
        self.schedule.register(group)
        app.add_typer(group, name=self.NAME, help=self.HELP)
        self.logger.debug("Registered the %s group.", self.NAME)

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.board.schedule.schedule import BoardSchedule


class ScheduleCommand(LifecycleCommand):
    """Command class of ``hscaffold board schedule``, which holds no logic.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        TOOL_HELP (str): Help of ``--tool``.
        CLOUD_HELP (str): Help of ``--cloud``.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "schedule"
    HELP: ClassVar[str] = "Show how to create the scheduled babysit task in each app that has a scheduler."
    TOOL_HELP: ClassVar[str] = "Show the guide of this AI coding tool only, by its id."
    CLOUD_HELP: ClassVar[str] = "Ask for a task that runs in the cloud, which is refused with the reason."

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
        """Give the method Typer runs for ``hscaffold board schedule``.

        Returns:
            Callable[..., None]: The bound ``schedule`` method.
        """
        return self.schedule

    def register(self, app: typer.Typer) -> None:
        """Add the ``schedule`` command to the ``board`` group.

        Args:
            app (typer.Typer): The ``board`` group.
        """
        app.command(name=self.NAME, help=self.HELP)(self.schedule)
        self.logger.debug("Registered the %s command.", self.NAME)

    def schedule(
        self,
        ctx: typer.Context,
        tool: Annotated[Optional[str], typer.Option("--tool", help=ScheduleCommand.TOOL_HELP)] = None,
        cloud: Annotated[bool, typer.Option("--cloud", help=ScheduleCommand.CLOUD_HELP)] = False,
    ) -> None:
        """Show the guides of the scheduled babysit task.

        Args:
            ctx (typer.Context): Context of the invocation.
            tool (Optional[str]): The id of the only AI coding tool to guide, every tool when ``None``.
            cloud (bool): Whether the person asks for a cloud task.
        """
        self.logger.debug("Show the scheduled task.")
        code = BoardSchedule(self._roots().project).show(tool, cloud)
        self._leave(ctx, ExitCode(code))

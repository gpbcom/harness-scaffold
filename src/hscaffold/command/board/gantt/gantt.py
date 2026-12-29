from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.ticket.schedule.gantt.gantt import RoadmapGantt


class GanttCommand(LifecycleCommand):
    """Command class of ``hscaffold board gantt``, which holds no logic.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        CHECK_HELP (str): Help of the ``--check`` option.
        CALIBRATE_HELP (str): Help of the ``--calibrate`` option.
        PILOTS_HELP (str): Help of the ``--pilots`` option.
        WRITE_HELP (str): Help of the ``--write`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "gantt"
    HELP: ClassVar[str] = (
        "Draw the parallel plan of the roadmap, check it, calibrate it, or list the pilots of a phase."
    )
    CHECK_HELP: ClassVar[str] = "Write nothing, and fail when the plan page or the chart is out of date."
    CALIBRATE_HELP: ClassVar[str] = "Print the agent hours of each size, calibrated from the phase P<n>."
    PILOTS_HELP: ClassVar[str] = "List the pilot tickets of the phase P<n>."
    WRITE_HELP: ClassVar[str] = "With --calibrate, write the calibration into the ticket graph."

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
        """Give the method Typer runs for ``hscaffold board gantt``.

        Returns:
            Callable[..., None]: The bound ``gantt`` method.
        """
        return self.gantt

    def register(self, app: typer.Typer) -> None:
        """Add the ``gantt`` command to the ``board`` group.

        Args:
            app (typer.Typer): The ``board`` group.
        """
        app.command(name=self.NAME, help=self.HELP)(self.gantt)
        self.logger.debug("Registered the %s command.", self.NAME)

    def gantt(
        self,
        ctx: typer.Context,
        check: Annotated[bool, typer.Option("--check", help=GanttCommand.CHECK_HELP)] = False,
        calibrate: Annotated[Optional[str], typer.Option("--calibrate", help=GanttCommand.CALIBRATE_HELP)] = None,
        pilots: Annotated[Optional[str], typer.Option("--pilots", help=GanttCommand.PILOTS_HELP)] = None,
        write: Annotated[bool, typer.Option("--write", help=GanttCommand.WRITE_HELP)] = False,
    ) -> None:
        """Draw, check or calibrate the parallel plan, or list the pilots of a phase.

        Args:
            ctx (typer.Context): Context of the invocation.
            check (bool): Whether to check the plan page and the chart.
            calibrate (Optional[str]): The phase to calibrate from.
            pilots (Optional[str]): The phase to list the pilots of.
            write (bool): Whether to write the calibration into the ticket graph.
        """
        self.logger.debug("Run the gantt command.")
        code = asyncio.run(RoadmapGantt(self._roots().project).dispatch(check, calibrate, pilots, write))
        self._leave(ctx, code)

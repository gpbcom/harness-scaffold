from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.module.telemetry.telemetry import Telemetry


class TelemetryCommand:
    """Command class of ``hscaffold telemetry``, which holds no logic and calls the telemetry module.

    Attributes:
        NAME (str): Name of the command group.
        HELP (str): Help of the group.
        ON_HELP (str): Help of ``telemetry on``.
        OFF_HELP (str): Help of ``telemetry off``.
        telemetry (Telemetry): The telemetry of the engine.
        logger (Logger): Logger instance.

    Notes:
        - Usage: ``hscaffold telemetry on|off``.
        - Telemetry is off until the person turns it on, for the project they are in.
        - Exit codes: 0 on success, 2 when the project is missing or the run is unattended.
    """

    NAME: ClassVar[str] = "telemetry"
    HELP: ClassVar[str] = "Turn the anonymous usage telemetry of this project on or off."
    ON_HELP: ClassVar[str] = "Turn the telemetry on, after showing what it sends."
    OFF_HELP: ClassVar[str] = "Turn the telemetry off and forget the queued events."

    def __init__(self, telemetry: Optional[Telemetry] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            telemetry (Optional[Telemetry]): The telemetry, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.telemetry = telemetry or Telemetry()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def register(self, app: typer.Typer) -> None:
        """Add the ``telemetry`` group, with its two sub-commands, to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        group = typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=True)
        group.command(name="on", help=self.ON_HELP)(self.turn_on)
        group.command(name="off", help=self.OFF_HELP)(self.turn_off)
        app.add_typer(group, name=self.NAME, help=self.HELP)
        self.logger.debug("Registered the %s group.", self.NAME)

    def turn_on(self) -> None:
        """Turn the telemetry on."""
        self.logger.debug("Telemetry on.")
        self.telemetry.turn_on()

    def turn_off(self) -> None:
        """Turn the telemetry off."""
        self.logger.debug("Telemetry off.")
        self.telemetry.turn_off()

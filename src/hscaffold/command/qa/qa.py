from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.command.qa.doctor import QaDoctorCommand
from hscaffold.command.qa.personas import QaPersonasCommand
from hscaffold.command.qa.replay import QaReplayCommand


class QaCommand(LifecycleCommand):
    """Command class of ``hscaffold qa``, which holds no logic and registers the QA persona fleet commands.

    Attributes:
        NAME (str): Name of the command group.
        HELP (str): Help of the group.
        doctor (QaDoctorCommand): The command class of ``doctor``.
        logger (Logger): Logger instance.

    Notes:
        - Usage: ``hscaffold qa personas [--dry-run]``, ``hscaffold qa doctor [--allowlist <file>]`` and
          ``hscaffold qa replay <fingerprint> [--item <ref>] [--target <url>] [--build <name>]``.
    """

    NAME: ClassVar[str] = "qa"
    HELP: ClassVar[str] = "Run the QA persona fleet of this project."

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.doctor = QaDoctorCommand()

    ############################
    # Publicly Exposed Methods #
    ############################

    def callback(self) -> Callable[..., None]:
        """Give the method Typer runs for the ``doctor`` command.

        Returns:
            Callable[..., None]: The callback of the doctor command.
        """
        return self.doctor.callback()

    def register(self, app: typer.Typer) -> None:
        """Add the ``qa`` group, with its sub-commands, to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        group = typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=True)
        QaPersonasCommand().register(group)
        self.doctor.register(group)
        QaReplayCommand().register(group)
        app.add_typer(group, name=self.NAME, help=self.HELP)
        self.logger.debug("Registered the %s group.", self.NAME)

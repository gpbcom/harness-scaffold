from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.spec.check import SpecCheckCommand
from hscaffold.command.spec.init import SpecInitCommand
from hscaffold.command.spec.new import SpecNewCommand
from hscaffold.core.terminal.version.version import PackageVersion


class SpecCommand:
    """Command class of the ``hscaffold spec`` group, which holds no logic and registers its commands.

    Attributes:
        NAME (str): Name of the command group.
        HELP (str): Help of the group.
        version (PackageVersion): Reader of the installed version.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "spec"
    HELP: ClassVar[str] = "Create and check the specifications folder and its pages."

    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            version (Optional[PackageVersion]): Reader of the version, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.version = version or PackageVersion()

    ############################
    # Publicly Exposed Methods #
    ############################

    def add_to(self, app: typer.Typer) -> None:
        """Add the ``spec`` group, with its commands, to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        group = typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=True)
        SpecInitCommand(version=self.version).register(group)
        SpecNewCommand().register(group)
        SpecCheckCommand().register(group)
        app.add_typer(group, name=self.NAME, help=self.HELP)
        self.logger.debug("Registered the %s group.", self.NAME)

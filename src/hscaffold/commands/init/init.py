from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.commands.lifecycle import LifecycleCommand
from hscaffold.modules.setup.wizards.wizard import SetupWizard
from hscaffold.terminal.package_version import PackageVersion


class InitCommand(LifecycleCommand):
    """Command class of ``hscaffold init``, which holds no logic and calls the setup wizard.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        FOLDER_HELP (str): Help of the ``FOLDER`` argument.
        version (PackageVersion): Reader of the installed version.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "init"
    HELP: ClassVar[str] = "Set up the harness and the skeleton of a new project."
    FOLDER_HELP: ClassVar[str] = "Folder of the new project, the current folder when omitted."

    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            version (Optional[PackageVersion]): Reader of the version, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.version = version or PackageVersion()

    ############################
    # Publicly Exposed Methods #
    ############################

    def callback(self) -> Callable[..., None]:
        """Give the method Typer runs for ``hscaffold init``.

        Returns:
            Callable[..., None]: The bound ``init`` method.
        """
        return self.init

    def init(
        self,
        ctx: typer.Context,
        folder: Annotated[Optional[Path], typer.Argument(help=InitCommand.FOLDER_HELP)] = None,
    ) -> None:
        """Start the setup wizard of a new project.

        Args:
            ctx (typer.Context): Context of the invocation.
            folder (Optional[Path]): Folder of the project, the current folder when ``None``.
        """
        self.logger.debug("Init, folder %s.", folder)
        code = SetupWizard(folder, self.version.read()).init()
        self._leave(ctx, code)

from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.module.setup.init.init import SetupLaunch


class InitCommand(LifecycleCommand):
    """Command class of ``hscaffold init``, which holds no logic and calls the setup launch.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        FOLDER_HELP (str): Help of the ``FOLDER`` argument.
        CONFIG_HELP (str): Help of the ``--config`` option.
        version (PackageVersion): Reader of the installed version.
        logger (Logger): Logger instance.

    Notes:
        - Usage: ``hscaffold init [FOLDER] [--config FILE]``.
        - ``--config`` replays the folder's ``harness.yaml`` and asks no question.
        - Exit codes: 0 when the setup ends healthy or the folder is already set up from the file.
        - Exit code 1 for a folder that holds a project, or a generation that ends with problems.
        - Exit code 2 for a refused file, or a ``--config`` that is not the folder's own ``harness.yaml``.
        - The setup is asynchronous: the command runs it with one ``asyncio.run``.
    """

    NAME: ClassVar[str] = "init"
    HELP: ClassVar[str] = "Set up the harness and the skeleton of a new project."
    FOLDER_HELP: ClassVar[str] = "Folder of the new project, the current folder when omitted."
    CONFIG_HELP: ClassVar[str] = "Replay the folder's harness.yaml and ask no question."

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
        config: Annotated[Optional[Path], typer.Option("--config", help=InitCommand.CONFIG_HELP)] = None,
    ) -> None:
        """Start the setup wizard, or replay the configuration file when given.

        Args:
            ctx (typer.Context): Context of the invocation.
            folder (Optional[Path]): Folder of the project, the current folder when ``None``.
            config (Optional[Path]): Configuration file to replay, ``None`` for the wizard.
        """
        self.logger.debug("Init, folder %s, config %s.", folder, config)
        self._leave(ctx, asyncio.run(SetupLaunch(folder, config, self.version.read()).launch()))

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.module.spec.folder.folder import SpecFolder


class SpecInitCommand(LifecycleCommand):
    """Command class of ``hscaffold spec init``, which holds no logic and calls the specifications folder module.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        FOLDER_HELP (str): Help of the ``--folder`` option.
        YES_HELP (str): Help of the ``--yes`` option.
        version (PackageVersion): Reader of the installed version.
        logger (Logger): Logger instance.

    Notes:
        - Usage: ``hscaffold spec init [--folder <path>] [--yes]``.
        - Exit codes: 0 on success or when there is nothing to do.
        - Exit code 1 for a module that is off, a foreign file, a template error, a drifted file left unwritten
          or a failed write.
        - Exit code 2 for a missing or invalid ``harness.yaml``, an invalid folder or a usage error.
    """

    NAME: ClassVar[str] = "init"
    HELP: ClassVar[str] = "Create the specifications folder from the templates."
    FOLDER_HELP: ClassVar[str] = "Folder of the specifications, docs/specs when omitted."
    YES_HELP: ClassVar[str] = "Write without asking."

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
        """Give the method Typer runs for ``hscaffold spec init``.

        Returns:
            Callable[..., None]: The bound ``init`` method.
        """
        return self.init

    def init(
        self,
        ctx: typer.Context,
        folder: Annotated[Optional[str], typer.Option("--folder", help=SpecInitCommand.FOLDER_HELP)] = None,
        assume_yes: Annotated[bool, typer.Option("--yes", help=SpecInitCommand.YES_HELP)] = False,
    ) -> None:
        """Create the specifications folder.

        Args:
            ctx (typer.Context): Context of the invocation.
            folder (Optional[str]): Folder of the specifications, ``docs/specs`` when ``None``.
            assume_yes (bool): Whether to write without asking.
        """
        self.logger.debug("Spec init, folder %s, yes %s.", folder, assume_yes)
        code = SpecFolder(self._roots(), self.version.read(), folder, assume_yes).init()
        self._leave(ctx, code)

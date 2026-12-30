from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.board.release.release import ReleaseFlow


class ReleaseCommand(LifecycleCommand):
    """Command class of ``hscaffold release``, which holds no logic.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        VERSION_HELP (str): Help of the ``version`` argument.
        DRY_RUN_HELP (str): Help of the ``--dry-run`` option.
        LOCAL_HELP (str): Help of the hidden ``--local`` option.
        LIST_HELP (str): Help of the ``--list`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "release"
    HELP: ClassVar[str] = "Release a version: start the release job on the host, which writes and merges the release."
    VERSION_HELP: ClassVar[str] = "Version to release, computed from the history when left out."
    DRY_RUN_HELP: ClassVar[str] = "Show what would be released and change nothing."
    LOCAL_HELP: ClassVar[str] = "Run the release steps here, as the host's release job does."
    LIST_HELP: ClassVar[str] = "List the releases the roadmap defines, with their state, and start nothing."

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
        """Give the method Typer runs for ``hscaffold release``.

        Returns:
            Callable[..., None]: The bound ``release`` method.
        """
        return self.release

    def register(self, app: typer.Typer) -> None:
        """Add the ``release`` command to the root application.

        Args:
            app (typer.Typer): The root application.
        """
        app.command(name=self.NAME, help=self.HELP)(self.release)
        self.logger.debug("Registered the %s command.", self.NAME)

    def release(
        self,
        ctx: typer.Context,
        version: Annotated[Optional[str], typer.Argument(help=ReleaseCommand.VERSION_HELP)] = None,
        dry_run: Annotated[bool, typer.Option("--dry-run", help=ReleaseCommand.DRY_RUN_HELP)] = False,
        local: Annotated[bool, typer.Option("--local", help=ReleaseCommand.LOCAL_HELP, hidden=True)] = False,
        listing: Annotated[bool, typer.Option("--list", help=ReleaseCommand.LIST_HELP)] = False,
    ) -> None:
        """Release a version.

        Args:
            ctx (typer.Context): Context of the invocation.
            version (Optional[str]): The version to release, or ``None`` to compute it.
            dry_run (bool): Whether to show what would be released and change nothing.
            local (bool): Whether the release steps run here, as the host's release job does.
            listing (bool): Whether to list the releases the roadmap defines and start nothing.
        """
        self.logger.debug("Release %s, dry run %s, local %s, list %s.", version, dry_run, local, listing)
        flow = ReleaseFlow(self._roots().project, version, dry_run, local, listing=listing)
        code = asyncio.run(flow.release())
        self._leave(ctx, ExitCode(code))

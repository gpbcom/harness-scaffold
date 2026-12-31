from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.module.lifecycle.uninstall.uninstall import Uninstall


class UninstallCommand(LifecycleCommand):
    """Command class of ``hscaffold uninstall``, which holds no logic and calls the uninstall module.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        SCOPE_HELP (str): Help of the ``--scope`` option.
        DRY_RUN_HELP (str): Help of the ``--dry-run`` option.
        YES_HELP (str): Help of the ``--yes`` option.
        PURGE_HELP (str): Help of the ``--purge-overrides`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "uninstall"
    HELP: ClassVar[str] = "Remove the managed files of one scope and its manifest, and leave every other file."
    SCOPE_HELP: ClassVar[str] = "Scope to uninstall, project or global."
    DRY_RUN_HELP: ClassVar[str] = "Show what would be removed and remove nothing."
    YES_HELP: ClassVar[str] = "Remove without asking."
    PURGE_HELP: ClassVar[str] = "Remove the overrides folder as well."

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
        """Give the method Typer runs for ``hscaffold uninstall``.

        Returns:
            Callable[..., None]: The bound ``uninstall`` method.
        """
        return self.uninstall

    def uninstall(
        self,
        ctx: typer.Context,
        scope: Annotated[Optional[AiToolScope], typer.Option("--scope", help=UninstallCommand.SCOPE_HELP)] = None,
        dry_run: Annotated[bool, typer.Option("--dry-run", help=UninstallCommand.DRY_RUN_HELP)] = False,
        assume_yes: Annotated[bool, typer.Option("--yes", help=UninstallCommand.YES_HELP)] = False,
        purge_overrides: Annotated[bool, typer.Option("--purge-overrides", help=UninstallCommand.PURGE_HELP)] = False,
    ) -> None:
        """Uninstall the harness from one scope.

        Args:
            ctx (typer.Context): Context of the invocation.
            scope (Optional[AiToolScope]): Scope to uninstall, required by the module.
            dry_run (bool): Whether to show what would be removed and remove nothing.
            assume_yes (bool): Whether to remove without asking.
            purge_overrides (bool): Whether to remove the overrides folder as well.
        """
        self.logger.debug(
            "Uninstall, scope %s, dry run %s, yes %s, purge %s.", scope, dry_run, assume_yes, purge_overrides
        )
        code = asyncio.run(Uninstall(self._roots(), scope, dry_run, assume_yes, purge_overrides).uninstall())
        self._leave(ctx, code)

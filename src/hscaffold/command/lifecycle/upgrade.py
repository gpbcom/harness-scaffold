from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.module.lifecycle.upgrade.upgrade import Upgrade


class UpgradeCommand(LifecycleCommand):
    """Command class of ``hscaffold upgrade``, which holds no logic and calls the upgrade module.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        SCOPE_HELP (str): Help of the ``--scope`` option.
        DRY_RUN_HELP (str): Help of the ``--dry-run`` option.
        YES_HELP (str): Help of the ``--yes`` option.
        version (PackageVersion): Reader of the installed version.
        lookup (Optional[AdapterLookup]): Adapter lookup to use, ``None`` lets the upgrade build its own.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "upgrade"
    HELP: ClassVar[str] = (
        "Preview every change to the managed files, then rewrite them from the templates and the overrides."
    )
    SCOPE_HELP: ClassVar[str] = "Scope to upgrade, project or global. Both scopes when omitted."
    DRY_RUN_HELP: ClassVar[str] = "Show the changes and write nothing."
    YES_HELP: ClassVar[str] = "Apply the changes without asking."

    def __init__(
        self,
        version: Optional[PackageVersion] = None,
        lookup: Optional[AdapterLookup] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the command.

        Args:
            version (Optional[PackageVersion]): Reader of the version, a default one when ``None``.
            lookup (Optional[AdapterLookup]): Adapter lookup to use, kept as given.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.version = version or PackageVersion()
        self.lookup = lookup

    ############################
    # Publicly Exposed Methods #
    ############################

    def callback(self) -> Callable[..., None]:
        """Give the method Typer runs for ``hscaffold upgrade``.

        Returns:
            Callable[..., None]: The bound ``upgrade`` method.
        """
        return self.upgrade

    def upgrade(
        self,
        ctx: typer.Context,
        scope: Annotated[Optional[AiToolScope], typer.Option("--scope", help=UpgradeCommand.SCOPE_HELP)] = None,
        dry_run: Annotated[bool, typer.Option("--dry-run", help=UpgradeCommand.DRY_RUN_HELP)] = False,
        assume_yes: Annotated[bool, typer.Option("--yes", help=UpgradeCommand.YES_HELP)] = False,
    ) -> None:
        """Upgrade the engine's managed files of one or both scopes.

        Args:
            ctx (typer.Context): Context of the invocation.
            scope (Optional[AiToolScope]): Scope to upgrade, both when ``None``.
            dry_run (bool): Whether to show the changes and write nothing.
            assume_yes (bool): Whether to apply the changes without asking.
        """
        self.logger.debug("Upgrade, scope %s, dry run %s, yes %s.", scope, dry_run, assume_yes)
        upgrade = Upgrade(self._roots(), self.version.read(), scope, dry_run, assume_yes, self.lookup)
        code = asyncio.run(upgrade.upgrade())
        self._leave(ctx, code)

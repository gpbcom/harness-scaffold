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
from hscaffold.module.lifecycle.doctor.doctor import Doctor


class DoctorCommand(LifecycleCommand):
    """Command class of ``hscaffold doctor``, which holds no logic and calls the doctor module.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        SCOPE_HELP (str): Help of the ``--scope`` option.
        DRIFT_ONLY_HELP (str): Help of the ``--drift-only`` option.
        version (PackageVersion): Reader of the installed version.
        lookup (Optional[AdapterLookup]): Adapter lookup to use, ``None`` lets the doctor build its own.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "doctor"
    HELP: ClassVar[str] = "Report what is installed in each scope and whether it is healthy, drift included."
    SCOPE_HELP: ClassVar[str] = "Scope to diagnose, project or global. Both scopes when omitted."
    DRIFT_ONLY_HELP: ClassVar[str] = "Report only the managed files that drifted."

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
        """Give the method Typer runs for ``hscaffold doctor``.

        Returns:
            Callable[..., None]: The bound ``doctor`` method.
        """
        return self.doctor

    def doctor(
        self,
        ctx: typer.Context,
        scope: Annotated[Optional[AiToolScope], typer.Option("--scope", help=DoctorCommand.SCOPE_HELP)] = None,
        drift_only: Annotated[bool, typer.Option("--drift-only", help=DoctorCommand.DRIFT_ONLY_HELP)] = False,
    ) -> None:
        """Diagnose the installation of one or both scopes.

        Args:
            ctx (typer.Context): Context of the invocation.
            scope (Optional[AiToolScope]): Scope to diagnose, both when ``None``.
            drift_only (bool): Whether to report only the drift.
        """
        self.logger.debug("Doctor, scope %s, drift only %s.", scope, drift_only)
        code = asyncio.run(Doctor(self._roots(), self.version.read(), scope, drift_only, self.lookup).doctor())
        self._leave(ctx, code)

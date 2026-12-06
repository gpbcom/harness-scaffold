from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Annotated, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.commands.package_version import PackageVersion
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.lifecycle.roots.roots import ScopeRoots
from hscaffold.modules.lifecycle.doctors.doctor import Doctor
from hscaffold.modules.lifecycle.toolsets.toolset import Toolset


class DoctorCommand:
    """Command class of ``hscaffold doctor``, which holds no logic and calls the doctor module.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        SCOPE_HELP (str): Help of the ``--scope`` option.
        DRIFT_ONLY_HELP (str): Help of the ``--drift-only`` option.
        version (PackageVersion): Reader of the installed version.
        toolset (Optional[Toolset]): Toolset to use, ``None`` lets the doctor build its own.
        logger (Logger): Logger of the command.
    """

    NAME: ClassVar[str] = "doctor"
    HELP: ClassVar[str] = "Report what is installed in each scope and whether it is healthy, drift included."
    SCOPE_HELP: ClassVar[str] = "Scope to diagnose, project or global. Both scopes when omitted."
    DRIFT_ONLY_HELP: ClassVar[str] = "Report only the managed files that drifted."

    def __init__(
        self,
        version: Optional[PackageVersion] = None,
        toolset: Optional[Toolset] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the command.

        Args:
            version (Optional[PackageVersion]): Reader of the version, a default one when ``None``.
            toolset (Optional[Toolset]): Toolset to use, kept as given.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.version = version or PackageVersion()
        self.toolset = toolset

    ############################
    # Publicly Exposed Methods #
    ############################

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
        roots = ScopeRoots(project=Path.cwd(), home=Path.home())
        code = Doctor(roots, self.version.read(), scope, drift_only, self.toolset).doctor()
        self.logger.info("Leaving %s with exit code %d.", self.NAME, int(code))
        ctx.exit(int(code))

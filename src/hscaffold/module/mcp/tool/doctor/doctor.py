from __future__ import annotations

# Standard library imports
import sys
from logging import Logger, getLogger
from typing import ClassVar, Optional, Type

# Third-party imports
from pydantic import BaseModel

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.module.lifecycle.doctor.diagnostic.diagnostic import Diagnostic
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.mcp.argument.argument import McpToolArguments
from hscaffold.model.module.mcp.catalog.entry.enums import McpOperation
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from hscaffold.module.mcp.tool.tool import McpTool


class DoctorTool(McpTool):
    """Give the diagnostic of the installation, recording nothing.

    Attributes:
        OPERATION (ClassVar[McpOperation]): ``McpOperation.DOCTOR``.
        OUTPUT_MODEL (ClassVar[Type[BaseModel]]): ``Diagnostic``.
        roots (ScopeRoots): The root folder of each scope.
        engine_version (str): The version of the running engine.
        lookup (Optional[AdapterLookup]): The adapters, the doctor's own when ``None``.
        logger (Logger): The logger of the tool.
    """

    OPERATION: ClassVar[McpOperation] = McpOperation.DOCTOR
    OUTPUT_MODEL: ClassVar[Type[BaseModel]] = Diagnostic

    def __init__(
        self,
        roots: ScopeRoots,
        engine_version: str,
        lookup: Optional[AdapterLookup] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the tool.

        Args:
            roots (ScopeRoots): The root folder of each scope.
            engine_version (str): The version of the running engine.
            lookup (Optional[AdapterLookup]): The adapters, the doctor's own when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.roots = roots
        self.engine_version = engine_version
        self.lookup = lookup

    ############################
    # Publicly Exposed Methods #
    ############################

    async def answer(self, arguments: McpToolArguments) -> Diagnostic:
        """Examine the installation, without recording who runs it.

        Args:
            arguments (McpToolArguments): The arguments of the call, of which only ``scope`` is read.

        Returns:
            Diagnostic: The facts of the run.
        """
        doctor = Doctor(
            roots=self.roots,
            engine_version=self.engine_version,
            scope=arguments.scope,
            drift_only=False,
            lookup=self.lookup,
            console=TerminalConsole(ModeProbe(plain=True, stdout=sys.stderr)),
        )
        diagnostic = await doctor.diagnose()
        self.logger.info("Diagnosed the installation with %d checks.", len(diagnostic.checks))
        return diagnostic

from __future__ import annotations

# Standard library imports
from importlib import import_module
from importlib.util import find_spec
from logging import Logger, getLogger
from types import ModuleType
from typing import ClassVar, Optional

# First-party imports
from hscaffold.module.mcp.exception import SEMcpLibraryMissing


class McpLibrary:
    """Probe and load the optional MCP library.

    Attributes:
        MODULE (ClassVar[str]): The top-level module of the library.
        EXTRA (ClassVar[str]): The extra of the package that installs the library.
        module (str): The top-level module probed.
        logger (Logger): The logger of the probe.

    Notes:
        - **No import statement ever names the library,** so ``hscaffold`` runs without it.
    """

    MODULE: ClassVar[str] = "mcp"
    EXTRA: ClassVar[str] = "harness-scaffold[mcp]"

    def __init__(self, module: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        """Create the probe.

        Args:
            module (Optional[str]): The top-level module to probe, or ``None`` for ``MODULE``.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        self.module = module if module else self.MODULE
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _missing(self) -> SEMcpLibraryMissing:
        """Build the refusal of a missing library.

        Returns:
            SEMcpLibraryMissing: The refusal to raise.
        """
        return SEMcpLibraryMissing(
            "The MCP library is not installed.",
            f"Install the extra: pip install '{self.EXTRA}', or uv tool install '{self.EXTRA}'.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def available(self) -> bool:
        """Tell whether the library is installed, without importing it.

        Returns:
            bool: ``True`` when the module is found.
        """
        return find_spec(self.module) is not None

    def require(self) -> None:
        """Refuse to go on without the library.

        Raises:
            SEMcpLibraryMissing: If the library is not installed.
        """
        if not self.available():
            self.logger.error("The MCP library is not installed: no module %s.", self.module)
            raise self._missing()
        self.logger.debug("The module %s is installed.", self.module)

    def load(self, name: str) -> ModuleType:
        """Import one module of the library.

        Args:
            name (str): The full name of the module.

        Returns:
            ModuleType: The imported module.

        Raises:
            SEMcpLibraryMissing: If the library is not installed or the module cannot be imported.
        """
        self.require()
        try:
            module = import_module(name)
        except ImportError as error:
            self.logger.error("Cannot import the module %s: %s.", name, type(error).__name__)
            raise self._missing() from error
        self.logger.debug("Loaded the module %s.", name)
        return module

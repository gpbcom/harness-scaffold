from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.flow import LifecycleFlow
from hscaffold.module.spec.exception import SESpecFolderInvalid, SESpecModuleOff


class SpecFlow(LifecycleFlow):
    """The base of the specification flows: the folder, the project root and the module switch.

    Attributes:
        DEFAULT_FOLDER (ClassVar[str]): The folder of the specifications, relative to the project root.
        MODULE_KEY (ClassVar[str]): The key of ``harness.yaml`` that switches the module on.
        root (Path): The project root.
        folder (str): The specifications folder relative to the root, with ``/`` separators.
        logger (Logger): Logger instance.
    """

    DEFAULT_FOLDER: ClassVar[str] = "docs/specs"
    MODULE_KEY: ClassVar[str] = "modules.specs"

    def __init__(
        self,
        roots: ScopeRoots,
        folder: Optional[str] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The root folder of each scope, the project one is used.
            folder (Optional[str]): The specifications folder, ``DEFAULT_FOLDER`` when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, AiToolScope.PROJECT, console)
        self.logger = logger if logger else getLogger(__name__)
        self.root = roots.project
        self.folder = folder if folder is not None else self.DEFAULT_FOLDER

    ############################
    # Internal Helpers Methods #
    ############################

    def _normalised_folder(self, folder: str) -> str:
        """Read the folder the person gave and refuse one outside the project.

        Args:
            folder (str): The folder as given.

        Returns:
            str: The folder with ``/`` separators and no trailing ``/``.

        Raises:
            SESpecFolderInvalid: When the folder is empty, absolute or holds a ``.`` or ``..`` segment.
        """
        text = folder.replace("\\", "/")
        if text.endswith("/"):
            text = text.rstrip("/") or "/"
        segments = text.split("/")
        if (
            not text.strip()
            or text.startswith("/")
            or re.match(r"^[A-Za-z]:", text)
            or "." in segments
            or ".." in segments
        ):
            self.logger.error("The specifications folder %r is not usable.", folder)
            raise SESpecFolderInvalid(
                f"Invalid folder: {folder!r}.",
                "Give a folder below the project root, such as docs/specs.",
            )
        self.logger.debug("Using the specifications folder %s.", text)
        return text

    def _spec_config(self) -> HarnessConfig:
        """Read ``harness.yaml`` and refuse a project whose specifications module is off.

        Returns:
            HarnessConfig: The validated configuration.

        Raises:
            SELifecycleConfigRefused: When ``harness.yaml`` cannot be used.
            SESpecModuleOff: When ``modules.specs`` is false.
        """
        config = self._load_config()
        if not config.modules.specs:
            self.logger.error("The module %s is off.", self.MODULE_KEY)
            raise SESpecModuleOff(
                f"The module {self.MODULE_KEY} is false in {self.CONFIG_FILE}.",
                f"Set {self.MODULE_KEY} to true in {self.CONFIG_FILE}.",
            )
        return config

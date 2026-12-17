from __future__ import annotations

# Standard library imports
from abc import ABC
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Tuple

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.exception import SEManifestFileError
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.exception import SELifecycleConfigRefused, SELifecycleManifestUnreadable


class LifecycleFlow(ABC):
    """The base of the lifecycle flows, ``Doctor``, ``Upgrade`` and ``Uninstall``, with what they share.

    Attributes:
        COMMAND (ClassVar[str]): The name of the command, set by each flow.
        CONFIG_FILE (ClassVar[str]): The configuration file, in the project root.
        YES_OPTION (ClassVar[str]): The option that answers the questions without a terminal.
        BACKUP_STAMP_FORMAT (ClassVar[str]): The UTC format of the name of a backup folder.
        SCOPES (ClassVar[Tuple[AiToolScope, ...]]): Every scope, project first.
        DOCTOR_ACTION (ClassVar[str]): What to do when a manifest cannot be read.
        roots (ScopeRoots): The root folder of each scope.
        scope (Optional[AiToolScope]): The scope the person chose, or ``None`` when none was given.
        console (TerminalConsole): The console everything is printed and asked through.
        logger (Logger): The logger of the flow.

    Notes:
        - **No file content and no credential is logged**, only paths, counts and the names of the errors.
        - Each flow keeps its own public method (``doctor``, ``upgrade``, ``uninstall``), which its command calls.
    """

    COMMAND: ClassVar[str]
    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    YES_OPTION: ClassVar[str] = "--yes"
    BACKUP_STAMP_FORMAT: ClassVar[str] = "%Y%m%dT%H%M%SZ"
    SCOPES: ClassVar[Tuple[AiToolScope, ...]] = (AiToolScope.PROJECT, AiToolScope.GLOBAL)
    DOCTOR_ACTION: ClassVar[str] = "Run hscaffold doctor to diagnose the manifest."

    def __init__(
        self,
        roots: ScopeRoots,
        scope: Optional[AiToolScope] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The root folder of each scope.
            scope (Optional[AiToolScope]): The scope the person chose, or ``None`` when none was given.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.roots = roots
        self.scope = scope
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _config_path(self) -> Path:
        """Give the path of ``harness.yaml``.

        Returns:
            Path: The configuration file in the project root.
        """
        return self.roots.project / self.CONFIG_FILE

    def _manifest_location(self) -> str:
        """Give the place of a manifest below its scope root, as the screens write it.

        Returns:
            str: The folder and the name of the manifest, joined with ``/``.
        """
        return f"{ManifestFile.FOLDER_NAME}/{ManifestFile.FILE_NAME}"

    def _backup_stamp(self) -> str:
        """Build the name of a new backup folder from the current time.

        Returns:
            str: The current UTC time in ``BACKUP_STAMP_FORMAT``.
        """
        return datetime.now(UTC).strftime(self.BACKUP_STAMP_FORMAT)

    def _load_config(self) -> HarnessConfig:
        """Load ``harness.yaml`` of the project.

        Returns:
            HarnessConfig: The validated configuration.

        Raises:
            SELifecycleConfigRefused: When the file is missing, unreadable, unparsable or invalid.
        """
        path = self._config_path()
        try:
            config = HarnessConfigFile().load(path)
        except (SEHarnessFileError, SEInvalidHarnessConfigException) as error:
            self.logger.error("The %s cannot be used: %s.", self.CONFIG_FILE, type(error).__name__)
            raise SELifecycleConfigRefused(f"Cannot use {self.CONFIG_FILE}: {error.cause}", error.action) from error
        self.logger.debug("Loaded %s.", path)
        return config

    def _read_manifest(self, root: Path) -> Optional[Manifest]:
        """Read the manifest of a scope.

        Args:
            root (Path): The root of the scope.

        Returns:
            Optional[Manifest]: The manifest, or ``None`` before the first generation.

        Raises:
            SELifecycleManifestUnreadable: When the manifest cannot be read or is invalid.
        """
        try:
            return ManifestFile().read(root)
        except SEManifestFileError as error:
            self.logger.error("The manifest of %s cannot be read: %s.", root, type(error).__name__)
            raise SELifecycleManifestUnreadable(
                f"Cannot read the manifest of {root}: {error.cause}", self.DOCTOR_ACTION
            ) from error

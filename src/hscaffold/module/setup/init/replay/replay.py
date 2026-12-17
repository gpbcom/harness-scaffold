from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.setup.check.credential.credential import CredentialScan
from hscaffold.module.setup.check.folder.folder import FolderCheck
from hscaffold.module.setup.exception import SESetupFolderAlreadySetUpError
from hscaffold.module.setup.generation.generation import SetupGeneration
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.setup.init.replay.exception import SESetupReplayConfigElsewhereError, SESetupReplayFileError
from hscaffold.module.setup.init.replay.registry.check import RegistryCheck
from hscaffold.module.setup.init.summary.unattended.summary import UnattendedSummary


class SetupReplay:
    """The replay of UC-F1-08, behind ``hscaffold init --config <file>``.

    Attributes:
        CONFIG_FILE (ClassVar[str]): The name of the configuration file of a project.
        ALREADY_SET_UP (ClassVar[str]): The line printed when the folder is already set up.
        UPGRADE_HINT (ClassVar[str]): The next step printed with it.
        folder (Path): The project folder.
        config_path (Path): The file replayed.
        roots (ScopeRoots): The project and home folders.
        registry (Registry): The registry of packs and adapters.
        console (TerminalConsole): The writer of the screens.
        engine_version (Optional[str]): The engine version, the installed one when ``None``.
        config_file (HarnessConfigFile): The reader of ``harness.yaml``.
        credentials (CredentialScan): The scan for credentials.
        names (RegistryCheck): The check of the names against the registry.
        folder_check (FolderCheck): The check of the folder.
        summary (UnattendedSummary): The summary printed without its question.
        logger (Logger): Logger instance.

    Notes:
        - **A replay asks no question**, with or without a terminal.
        - Every refusal of the checks is raised before any file is written.
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    ALREADY_SET_UP: ClassVar[str] = "Already set up from {path}: nothing to do."
    UPGRADE_HINT: ClassVar[str] = "Use `hscaffold upgrade` to change it."

    def __init__(
        self,
        folder: Path,
        config_path: Path,
        home: Optional[Path] = None,
        registry: Optional[Registry] = None,
        console: Optional[TerminalConsole] = None,
        engine_version: Optional[str] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the replay.

        Args:
            folder (Path): The project folder.
            config_path (Path): The file to replay.
            home (Optional[Path]): The home folder, the user's when ``None``.
            registry (Optional[Registry]): The registry, ``Registry()`` when ``None``.
            console (Optional[TerminalConsole]): The writer, ``TerminalConsole()`` when ``None``.
            engine_version (Optional[str]): The engine version, the installed one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.folder = folder.resolve()
        self.config_path = config_path.resolve()
        self.roots = ScopeRoots(project=self.folder, home=home if home else Path.home())
        self.registry = registry if registry else Registry()
        self.console = console if console else TerminalConsole()
        self.engine_version = engine_version
        self.config_file = HarnessConfigFile()
        self.credentials = CredentialScan()
        self.names = RegistryCheck(self.registry)
        self.folder_check = FolderCheck()
        self.summary = UnattendedSummary(self.console, PackSet(self.registry), AdapterLookup(self.registry))
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def load_config(self) -> HarnessConfig:
        """Load and validate the file to replay.

        Returns:
            HarnessConfig: The validated configuration.

        Raises:
            SESetupReplayConfigElsewhereError: If the file is not the harness.yaml of the folder.
            SESetupReplayFileError: If the file is missing, unreadable or not YAML.
        """
        expected = (self.folder / self.CONFIG_FILE).resolve()
        if self.config_path != expected:
            self.logger.error("The file %s is not %s.", self.config_path, expected)
            raise SESetupReplayConfigElsewhereError(
                f"{self.config_path} is not {expected}.",
                f"Copy the file to {expected}, or run the command from the folder of the file.",
            )
        try:
            return self.config_file.load(self.config_path)
        except SEHarnessFileError as error:
            self.logger.error("The file %s cannot be loaded: %s.", self.config_path, type(error).__name__)
            raise SESetupReplayFileError(error.cause, error.action) from error

    async def replay(self) -> ExitCode:
        """Replay the saved setup, asking no question.

        Returns:
            ExitCode: ``SUCCESS`` when done or already set up, ``FAILURE`` when the generation failed.

        Notes:
            - **Every refusal is raised before any file is written.**
        """
        config = self.load_config()
        self.credentials.scan_config(config)
        self.names.check_names(config)
        try:
            self.folder_check.check(self.folder)
        except SESetupFolderAlreadySetUpError:
            self.logger.info("The folder %s is already set up.", self.folder)
            self.console.line(LineKind.INFORMATION, self.ALREADY_SET_UP.format(path=self.config_path))
            self.console.line(LineKind.NEXT_STEP, self.UPGRADE_HINT)
            return ExitCode.SUCCESS
        self.summary.display_summary(config, self.folder)
        generation = SetupGeneration(
            self.roots,
            engine_version=self.engine_version,
            packs=PackSet(self.registry),
            lookup=AdapterLookup(self.registry),
            console=self.console,
        )
        code = await generation.generate()
        self.logger.info("Replayed %s with the exit code %s.", self.config_path, code.value)
        return code

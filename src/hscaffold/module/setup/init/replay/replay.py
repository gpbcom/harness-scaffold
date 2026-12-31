from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.registry.exception import SERegistryUnknownNameError
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.language.exception import SELanguageConfigUnknownToolchain
from hscaffold.model.core.config.language.toolchain.toolchain import PackToolchains
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.setup.check.credential.credential import CredentialScan
from hscaffold.module.setup.check.folder.folder import FolderCheck
from hscaffold.module.setup.exception import SESetupFolderAlreadySetUpError
from hscaffold.module.setup.generation.generation import SetupGeneration
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.setup.init.replay.exception import (
    SESetupReplayConfigElsewhereError,
    SESetupReplayFileError,
    SESetupReplayUnknownNameError,
)
from hscaffold.module.setup.init.summary.summary import SummaryFlow


class SetupReplay:
    """The replay of UC-F1-08, behind ``hscaffold init --config <file>``.

    Attributes:
        CONFIG_FILE (ClassVar[str]): The name of the configuration file of a project.
        ALREADY_SET_UP (ClassVar[str]): The line printed when the folder is already set up.
        UPGRADE_HINT (ClassVar[str]): The next step printed with it.
        LANGUAGES_FIELD (ClassVar[str]): The name of the languages key, used in messages.
        AI_TOOLS_FIELD (ClassVar[str]): The name of the AI tools key, used in messages.
        folder (Path): The project folder.
        config_path (Path): The file replayed.
        roots (ScopeRoots): The project and home folders.
        registry (Registry): The registry of packs and adapters.
        console (TerminalConsole): The writer of the screens.
        engine_version (Optional[str]): The engine version, the installed one when ``None``.
        config_file (HarnessConfigFile): The reader of ``harness.yaml``.
        credentials (CredentialScan): The scan for credentials.
        packs (PackSet): The language packs of a configuration.
        lookup (AdapterLookup): The AI tool adapters of a configuration.
        folder_check (FolderCheck): The check of the folder.
        summary (SummaryFlow): The summary, printed without its question.
        logger (Logger): Logger instance.

    Notes:
        - **A replay asks no question**, with or without a terminal.
        - Every refusal of the checks is raised before any file is written.
        - The Git host and the project-management tool are not looked up in the registry: their adapters come in P4.
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    ALREADY_SET_UP: ClassVar[str] = "Already set up from {path}: nothing to do."
    UPGRADE_HINT: ClassVar[str] = "Use `hscaffold upgrade` to change it."
    LANGUAGES_FIELD: ClassVar[str] = "languages"
    AI_TOOLS_FIELD: ClassVar[str] = "ai-tools"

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
            registry (Optional[Registry]): The registry, ``Registry([GitHostAdapter.CONTRACT])`` when ``None``.
            console (Optional[TerminalConsole]): The writer, ``TerminalConsole()`` when ``None``.
            engine_version (Optional[str]): The engine version, the installed one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.folder = folder.resolve()
        self.config_path = config_path.resolve()
        self.roots = ScopeRoots(project=self.folder, home=home if home else Path.home())
        self.registry = registry if registry else Registry([GitHostAdapter.CONTRACT])
        self.console = console if console else TerminalConsole()
        self.engine_version = engine_version
        self.config_file = HarnessConfigFile()
        self.credentials = CredentialScan()
        self.packs = PackSet(self.registry)
        self.lookup = AdapterLookup(self.registry)
        self.folder_check = FolderCheck()
        self.summary = SummaryFlow(self.console, self.packs, self.lookup)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse_name(self, field: str, name: str, error: SERegistryUnknownNameError) -> SESetupReplayUnknownNameError:
        """Log an unknown name and build the exception that reports it.

        Args:
            field (str): The key of harness.yaml that holds the name.
            name (str): The unknown name.
            error (SERegistryUnknownNameError): The error of the registry.

        Returns:
            SESetupReplayUnknownNameError: The exception to raise.
        """
        return SESetupReplayUnknownNameError(
            f"Invalid {field}: {name!r}. "  # noqa: E501
            f"{error.cause}",
            error.action,
        )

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

    def check_names(self, config: HarnessConfig) -> List[PackToolchains]:
        """Check the names and the toolchains of a configuration, reading and writing no file.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[PackToolchains]: The declared toolchains of each pack, in order, the default first.

        Raises:
            SESetupReplayUnknownNameError: When a language or an AI tool is not installed.
            SELanguageConfigUnknownToolchain: When a toolchain is not one the pack declares.
        """
        for pack_id, _ in self.packs.entries(config):
            try:
                self.registry.check(RegistryKind.LANGUAGE_PACK, pack_id)
            except SERegistryUnknownNameError as error:
                self.logger.error("The name %r of %s is not installed.", pack_id, self.LANGUAGES_FIELD)
                raise self._refuse_name(self.LANGUAGES_FIELD, pack_id, error) from error
        for tool in config.ai_tools:
            try:
                self.registry.check(RegistryKind.AI_TOOL, tool.id.value)
            except SERegistryUnknownNameError as error:
                self.logger.error("The name %r of %s is not installed.", tool.id.value, self.AI_TOOLS_FIELD)
                raise self._refuse_name(self.AI_TOOLS_FIELD, tool.id.value, error) from error
        toolchains = self.summary.toolchains(config)
        try:
            config.check_toolchains(toolchains)
        except SELanguageConfigUnknownToolchain as error:
            self.logger.error("A toolchain of harness.yaml is not declared: %s", type(error).__name__)
            raise
        self.logger.info("Checked %d languages and %d AI tools.", len(toolchains), len(config.ai_tools))
        return toolchains

    async def replay(self) -> ExitCode:
        """Replay the saved setup, asking no question.

        Returns:
            ExitCode: ``SUCCESS`` when done or already set up, ``FAILURE`` when the generation failed.

        Notes:
            - **Every refusal is raised before any file is written.**
        """
        config = self.load_config()
        self.credentials.scan_config(config)
        self.check_names(config)
        try:
            self.folder_check.check(self.folder)
        except SESetupFolderAlreadySetUpError:
            self.logger.info("The folder %s is already set up.", self.folder)
            self.console.line(LineKind.INFORMATION, self.ALREADY_SET_UP.format(path=self.config_path))
            self.console.line(LineKind.NEXT_STEP, self.UPGRADE_HINT)
            return ExitCode.SUCCESS
        self.summary.display_unattended(config, self.folder)
        generation = SetupGeneration(
            self.roots,
            engine_version=self.engine_version,
            packs=self.packs,
            lookup=self.lookup,
            console=self.console,
        )
        code = await generation.generate()
        self.logger.info("Replayed %s with the exit code %s.", self.config_path, code.value)
        return code

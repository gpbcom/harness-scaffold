from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.extension.pack.scanner import CodeItemScanner
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.extension.pack.code.item.item import CodeItem
from hscaffold.model.extension.pack.code.model.model import CodeModel
from hscaffold.model.extension.pack.description.description import PackDescription
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.extension.pack.exception import SELanguagePackCommandsRefusedError
from hscaffold.model.extension.pack.lack.lack import PackLack
from hscaffold.model.extension.pack.merge.file.file import MergeableFile
from hscaffold.model.extension.pack.recognition.recognition import PackRecognition
from hscaffold.model.extension.pack.release.artefact.artefact import ReleaseArtefact
from hscaffold.model.extension.pack.rule.rule import PackRule
from hscaffold.model.extension.pack.settings.setting import PackSetting
from hscaffold.model.extension.pack.skeleton.file.file import SkeletonFile
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand
from hscaffold.model.extension.pack.toolchain.proposal.proposal import CommandProposal
from hscaffold.model.extension.pack.tree.language.language import TreeLanguage
from hscaffold.model.extension.registry.contract.contract import RegistryContract
from hscaffold.model.extension.registry.enums import RegistryKind


class LanguagePack(ABC):
    """Interface of a language pack (I-T02-01), which teaches the engine one language.

    Attributes:
        INTERFACE_VERSION (ClassVar[str]): The interface version the pack speaks.
        OPERATIONS (ClassVar[Tuple[str, ...]]): The operations every pack implements.
        TAKES_COMMANDS (ClassVar[bool]): Whether the pack takes its commands from its ``languages`` entry.
        COMMAND_NAMES (ClassVar[Tuple[str, ...]]): The commands every toolchain holds at least.
        PACKAGE_INDEXES_KEY (ClassVar[str]): The key of the pack's entry of ``app.yaml`` that lists its package
            indexes.
        CONTRACT (ClassVar[RegistryContract]): The contract the registry checks a language pack against.
        logger (Logger): Logger of the pack.
        scanner (CodeItemScanner): The scanner of the pack, one that scans nothing until a pack replaces it.

    Notes:
        - **The pack holds no state, calls no network, never prints and never exits**: it only says what to
          run, write and check.
        - The engine runs the commands the pack returns.
        - A pack imports the engine's models and interfaces, never another pack.
    """

    INTERFACE_VERSION: ClassVar[str] = "1"
    OPERATIONS: ClassVar[Tuple[str, ...]] = (
        "describe",
        "recognise",
        "skeleton",
        "commands",
        "checks",
        "hook_commands",
        "ci_steps",
        "config_files",
        "read_settings",
        "rules",
        "agent_instructions",
        "scan",
    )
    TAKES_COMMANDS: ClassVar[bool] = False
    COMMAND_NAMES: ClassVar[Tuple[str, ...]] = ("install", "format", "lint", "typecheck", "test")
    PACKAGE_INDEXES_KEY: ClassVar[str] = "package-indexes"
    CONTRACT: ClassVar[RegistryContract] = RegistryContract(
        kind=RegistryKind.LANGUAGE_PACK,
        interface_versions=["1"],
        operations=list(OPERATIONS),
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the pack.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.scanner: CodeItemScanner = CodeItemScanner()

    ############################
    # Publicly Exposed Methods #
    ############################

    def scanned_kinds(self) -> List[CodeItemKind]:
        """List the kinds of code item the pack's scanner finds.

        Returns:
            List[CodeItemKind]: The kinds, empty for a pack that scans nothing.
        """
        return list(self.scanner.KINDS)

    def tree_languages(self) -> List[TreeLanguage]:
        """List the languages whose syntax trees the pack lets the ``structure`` rules query.

        Returns:
            List[TreeLanguage]: The languages, empty for a pack that lets no structure rule query its files.

        Notes:
            - This is the Proposed operation of I-T02-01. It is not abstract, and not in ``OPERATIONS``, so that
              a pack written before it still passes the registry's check.
        """
        return []

    def code_models(self, path: str, source: str) -> List[CodeModel]:
        """List the data models and migrations of one source file, to check against the data model pages.

        Args:
            path (str): The path of the file, relative to the project.
            source (str): The text of the file.

        Returns:
            List[CodeModel]: The models and migrations, empty in the base.

        Notes:
            - This is an optional operation of I-T02-01 (BR-F4-12). It is not abstract, and not in ``OPERATIONS``.
        """
        self.logger.debug("The pack reads no models in %s.", path)
        return []

    def mergeable_files(self) -> List[MergeableFile]:
        """List the files of a project that tickets may change at once and merge without a conflict.

        Returns:
            List[MergeableFile]: The files of the pack, in file order, empty when its entry lists none.

        Raises:
            SEInvalidMergeableFileException: When an entry of the list is not valid.

        Notes:
            - This is an optional operation of I-T02-01. It is not abstract, and not in ``OPERATIONS``.
            - The list is data: the ``mergeable-files`` key of the pack's entry of ``app.yaml``.
        """
        entries = AppConfigFile().find("pack", self.describe().id, "mergeable-files")
        if not isinstance(entries, list):
            self.logger.debug("The pack %s lists no mergeable files.", self.describe().id)
            return []
        files = [MergeableFile.model_validate(entry) for entry in entries]
        self.logger.debug("Read %d mergeable files of the pack %s.", len(files), self.describe().id)
        return files

    def package_indexes(self) -> List[str]:
        """List the package indexes the pack's tools download from, which a writing agent run may reach.

        Returns:
            List[str]: The indexes in lower case, sorted and each once, empty when the pack's entry lists none.

        Notes:
            - This is an optional operation of I-T02-01. It is neither abstract nor in ``OPERATIONS``.
            - The list is data: the ``package-indexes`` key of the pack's entry of ``app.yaml`` (REQ-T13-15).
            - An entry that is not a non-empty string is left out, with a warning.
        """
        pack_id = self.describe().id
        entries = AppConfigFile().find("pack", pack_id, self.PACKAGE_INDEXES_KEY)
        if not isinstance(entries, list):
            self.logger.debug("The pack %s lists no package indexes.", pack_id)
            return []
        indexes: Set[str] = set()
        for entry in entries:
            if isinstance(entry, str) and entry.strip():
                indexes.add(entry.strip().lower())
            else:
                self.logger.warning("Left out a package index of the pack %s that is not a name.", pack_id)
        self.logger.debug("Read %d package indexes of the pack %s.", len(indexes), pack_id)
        return sorted(indexes)

    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]:
        """List the commands that write a release's version into the pack's manifests.

        Args:
            version (str): The version of the release.
            folders (Sequence[str]): The folders whose manifests take the version.

        Returns:
            List[CiStep]: One neutral step per command, empty in the base.

        Notes:
            - This is an optional operation of I-T02-01. It is neither abstract nor in ``OPERATIONS``.
        """
        return []

    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]:
        """List the package artefacts a release of the pack's language produces.

        Args:
            config (HarnessConfig): The configuration of the harness.

        Returns:
            List[ReleaseArtefact]: The package artefacts, empty in the base.

        Notes:
            - This is an optional operation of I-T02-01. It is neither abstract nor in ``OPERATIONS``.
        """
        return []

    def configured(self, config: HarnessConfig) -> LanguagePack:
        """Return the pack as its entry of the configuration sets it.

        Args:
            config (HarnessConfig): The configuration of the harness.

        Returns:
            LanguagePack: The pack itself.

        Raises:
            SELanguagePackCommandsRefusedError: When the entry of the pack holds ``commands`` or ``release`` and the
                pack takes no commands.

        Notes:
            - This is an optional operation of I-T02-01. It is not abstract, and not in ``OPERATIONS``.
        """
        pack_id = self.describe().id
        for entry in config.languages:
            if entry.id == pack_id and entry.commands and not self.TAKES_COMMANDS:
                self.logger.error("The entry %s sets commands, which this pack does not take.", pack_id)
                raise SELanguagePackCommandsRefusedError(
                    pack_id,
                    f"The languages entry {pack_id} sets commands, which its pack does not take.",
                    "Remove commands from the entry, or use the pack that takes them.",
                )
            if entry.id == pack_id and entry.release is not None and not self.TAKES_COMMANDS:
                self.logger.error("The entry %s sets release, which this pack does not take.", pack_id)
                raise SELanguagePackCommandsRefusedError(
                    pack_id,
                    f"The languages entry {pack_id} sets release, which its pack does not take.",
                    "Remove release from the entry, or use the pack that takes it.",
                )
        self.logger.debug("Kept the pack %s as its entry sets it.", pack_id)
        return self

    def lacks(self) -> List[PackLack]:
        """List the commands the pack lacks, with what replaces each.

        Returns:
            List[PackLack]: The lacks, empty for a pack that lacks none.

        Notes:
            - This is an optional operation of I-T02-01. It is not abstract, and not in ``OPERATIONS``.
        """
        return []

    def propose_commands(self, folder: Path) -> List[CommandProposal]:
        """List the commands found in an existing project, writing nothing.

        Args:
            folder (Path): The folder of the project.

        Returns:
            List[CommandProposal]: The commands, each with the file and the line it was found at.

        Notes:
            - This is an optional operation of I-T02-01. It is not abstract, and not in ``OPERATIONS``.
        """
        return []

    @abstractmethod
    def describe(self) -> PackDescription:
        """Describe the pack.

        Returns:
            PackDescription: Its id, name, extensions, interface version, toolchains and comment styles.
        """

    @abstractmethod
    def recognise(self, folder: Path) -> Optional[PackRecognition]:
        """Recognise the language in a folder.

        Args:
            folder (Path): The folder to look in.

        Returns:
            Optional[PackRecognition]: The folders and package manager found, or ``None`` when nothing is found.
        """

    @abstractmethod
    def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]:
        """List the files of the project skeleton, without writing any.

        Args:
            config (HarnessConfig): The configuration of the harness.
            folders (Sequence[str]): The folders the pack may write in.

        Returns:
            List[SkeletonFile]: The files to write.

        Raises:
            SELanguagePackTargetOutsideError: When a target is outside the folders.
        """

    @abstractmethod
    def commands(self, toolchain: str) -> List[ToolchainCommand]:
        """List the commands of one toolchain.

        Args:
            toolchain (str): The toolchain, one of those of ``describe``.

        Returns:
            List[ToolchainCommand]: At least the ``COMMAND_NAMES``, plus ``e2e`` where there is one.

        Raises:
            SELanguagePackToolchainUnknownError: When the toolchain is not one of ``describe().toolchains``.
        """

    @abstractmethod
    def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]:
        """List the commands that check the changed paths.

        Args:
            changed_paths (Sequence[str]): The paths that changed.

        Returns:
            List[ToolchainCommand]: The checks to run.
        """

    @abstractmethod
    def hook_commands(self, path: str) -> List[ToolchainCommand]:
        """List the commands of the hooks for one file.

        Args:
            path (str): The path of the file.

        Returns:
            List[ToolchainCommand]: The command that formats the file and the one that checks it, empty for a file
                the pack does not own.
        """

    @abstractmethod
    def ci_steps(self, config: HarnessConfig) -> List[CiStep]:
        """List the steps of the continuous integration.

        Args:
            config (HarnessConfig): The configuration of the harness.

        Returns:
            List[CiStep]: The steps to run.
        """

    @abstractmethod
    def config_files(self) -> List[str]:
        """List the name patterns of the tools' configuration files.

        Returns:
            List[str]: The patterns.
        """

    @abstractmethod
    def read_settings(self, file: Path) -> List[PackSetting]:
        """Read the settings of one configuration file.

        Args:
            file (Path): The file to read.

        Returns:
            List[PackSetting]: The settings found.

        Raises:
            SELanguagePackSettingsUnreadableError: When the file cannot be parsed, naming the file and the line.
        """

    @abstractmethod
    def rules(self) -> List[PackRule]:
        """List the rules the pack enforces.

        Returns:
            List[PackRule]: The rules.
        """

    @abstractmethod
    def agent_instructions(self, kind: str) -> List[str]:
        """List the instructions the pack gives to an agent.

        Args:
            kind (str): The kind of instructions.

        Returns:
            List[str]: The instructions, empty for a kind the pack does not know.
        """

    @abstractmethod
    def scan(self, path: str, source: str) -> List[CodeItem]:
        """List the code items of one source file.

        Args:
            path (str): The path of the file.
            source (str): The text of the file.

        Returns:
            List[CodeItem]: The items found, one of kind ``CodeItemKind.GAP`` for a file the pack cannot parse.
        """

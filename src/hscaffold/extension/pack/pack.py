from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.extension.pack.scanner import CodeItemScanner
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.extension.pack.code.item.item import CodeItem
from hscaffold.model.extension.pack.description.description import PackDescription
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.extension.pack.recognition.recognition import PackRecognition
from hscaffold.model.extension.pack.rule.rule import PackRule
from hscaffold.model.extension.pack.settings.setting import PackSetting
from hscaffold.model.extension.pack.skeleton.file.file import SkeletonFile
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand
from hscaffold.model.extension.pack.tree.language.language import TreeLanguage
from hscaffold.model.extension.registry.contract.contract import RegistryContract
from hscaffold.model.extension.registry.enums import RegistryKind


class LanguagePack(ABC):
    """Interface of a language pack (I-T02-01), which teaches the engine one language.

    Attributes:
        INTERFACE_VERSION (ClassVar[str]): The interface version the pack speaks.
        OPERATIONS (ClassVar[Tuple[str, ...]]): The operations every pack implements.
        COMMAND_NAMES (ClassVar[Tuple[str, ...]]): The commands every toolchain holds at least.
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
    COMMAND_NAMES: ClassVar[Tuple[str, ...]] = ("install", "format", "lint", "typecheck", "test")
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

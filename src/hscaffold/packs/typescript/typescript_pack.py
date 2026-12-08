from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.language_packs.ci_steps.ci_step import CiStep
from hscaffold.models.language_packs.code_items.code_item import CodeItem
from hscaffold.models.language_packs.descriptions.description import PackDescription
from hscaffold.models.language_packs.recognitions.recognition import PackRecognition
from hscaffold.models.language_packs.rules.rule import PackRule
from hscaffold.models.language_packs.settings.setting import PackSetting
from hscaffold.models.language_packs.skeleton_files.skeleton_file import SkeletonFile
from hscaffold.models.language_packs.toolchain_commands.toolchain_command import ToolchainCommand
from hscaffold.packs.language_pack import LanguagePack
from hscaffold.packs.typescript.code_items.code_item_scanner import TypeScriptCodeItemScanner
from hscaffold.packs.typescript.settings.setting_eslint import EslintSettingReader
from hscaffold.packs.typescript.settings.setting_prettier import PrettierSettingReader
from hscaffold.packs.typescript.settings.setting_reader import SettingReader
from hscaffold.packs.typescript.settings.setting_tsconfig import TsconfigSettingReader
from hscaffold.packs.typescript.skeletons.skeleton import TypeScriptSkeleton
from hscaffold.packs.typescript.toolchains.toolchain import TypeScriptToolchain


class TypeScriptPack(LanguagePack):
    """The TypeScript language pack: pnpm, Vite, ESLint, Prettier, Vitest and Playwright, with npm and Jest variants.

    Attributes:
        ID (ClassVar[str]): ``typescript``.
        NAME (ClassVar[str]): ``TypeScript``.
        MARKER (ClassVar[str]): The file that marks a TypeScript project.
        DEFAULT_TOOLCHAIN (ClassVar[str]): The toolchain ``skeleton`` uses.
        SKIPPED_FOLDER (ClassVar[str]): The folder recognition never enters.
        LOCK_FILES (ClassVar[Tuple[Tuple[str, str], ...]]): Each lock file with the package manager it names.
        CONFIG_PATTERNS (ClassVar[Tuple[str, ...]]): The name patterns of the tools' configuration files.
        RULES (ClassVar[Tuple[PackRule, ...]]): The rules the pack enforces.
        INSTRUCTIONS (ClassVar[Dict[str, Tuple[str, ...]]]): The instructions given to each kind of agent.
        logger (Logger): Logger instance.
        toolchain (TypeScriptToolchain): The commands, checks, hooks and CI steps.
        skeleton_builder (TypeScriptSkeleton): The skeleton files.
        readers (List[SettingReader]): The readers of the configuration files.
        scanner (TypeScriptCodeItemScanner): The scanner of code items.

    Notes:
        - Every operation is a pure function of its inputs and the files it reads.
    """

    ID: ClassVar[str] = "typescript"
    NAME: ClassVar[str] = "TypeScript"
    MARKER: ClassVar[str] = "package.json"
    DEFAULT_TOOLCHAIN: ClassVar[str] = "default"
    SKIPPED_FOLDER: ClassVar[str] = "node_modules"
    LOCK_FILES: ClassVar[Tuple[Tuple[str, str], ...]] = (
        ("pnpm-lock.yaml", "pnpm"),
        ("package-lock.json", "npm"),
        ("yarn.lock", "yarn"),
        ("bun.lock", "bun"),
        ("bun.lockb", "bun"),
    )
    CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = (
        "eslint.config.*",
        ".prettierrc",
        ".prettierrc.json",
        ".prettierrc.yaml",
        ".prettierrc.yml",
        "tsconfig.json",
        "tsconfig.*.json",
    )
    RULES: ClassVar[Tuple[PackRule, ...]] = (
        PackRule(
            name="typescript-strict",
            statement="TypeScript compiles in strict mode with no type error.",
            enforcers=["pnpm run typecheck"],
        ),
        PackRule(name="eslint-clean", statement="ESLint reports no error.", enforcers=["pnpm run lint"]),
        PackRule(
            name="prettier-formatted",
            statement="Every file is formatted by Prettier.",
            enforcers=["pnpm exec prettier --check ."],
        ),
        PackRule(name="unit-tests-pass", statement="The unit tests pass.", enforcers=["pnpm run test"]),
        PackRule(
            name="e2e-tests-pass",
            statement="The Playwright end-to-end tests pass.",
            enforcers=["pnpm exec playwright test"],
        ),
    )
    INSTRUCTIONS: ClassVar[Dict[str, Tuple[str, ...]]] = {
        "planner": (
            "Plan each task so that it touches the files of one package of the project.",
            "Give every task the commands that prove it is done: lint, typecheck and test.",
            "Write the tests of a task before its code, and keep each type strict.",
        ),
        "worker": (
            "Run `pnpm run lint` and fix every error it reports.",
            "Run `pnpm run typecheck` and fix every type error, never loosening the strict mode.",
            "Run `pnpm run test` and make the tests pass without changing them.",
            "Format every file you edit with Prettier, and never format a whole folder.",
        ),
        "reviewer": (
            "Check that lint, typecheck and the tests pass.",
            "Check that no type is widened to `any` and that no lint rule is switched off without a reason.",
            "Check that every new behaviour has a unit test, and every new screen a Playwright test.",
        ),
    }

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the pack and the helpers it delegates to.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.toolchain = TypeScriptToolchain()
        self.skeleton_builder = TypeScriptSkeleton()
        self.readers: List[SettingReader] = [
            EslintSettingReader(),
            PrettierSettingReader(),
            TsconfigSettingReader(),
        ]
        self.scanner = TypeScriptCodeItemScanner()

    ############################
    # Internal Helpers Methods #
    ############################

    def _owned_folders(self, folder: Path) -> List[str]:
        """List the folders of a project that hold a ``package.json``.

        Args:
            folder (Path): The folder to look in.

        Returns:
            List[str]: ``["."]`` when the folder holds one, else its sorted sub-folders that do.
        """
        if (folder / self.MARKER).is_file():
            self.logger.debug("The folder %s holds a %s.", folder, self.MARKER)
            return ["."]
        names = sorted(
            child.name
            for child in folder.iterdir()
            if child.is_dir()
            and child.name != self.SKIPPED_FOLDER
            and not child.name.startswith(".")
            and (child / self.MARKER).is_file()
        )
        self.logger.debug("Found %d owned sub-folders in %s.", len(names), folder)
        return names

    def _lock_manager(self, folder: Path, owned: Sequence[str]) -> Optional[str]:
        """Name the package manager of the first lock file found.

        Args:
            folder (Path): The folder recognised.
            owned (Sequence[str]): The folders it owns.

        Returns:
            Optional[str]: The package manager, or ``None`` without a lock file.
        """
        for place in [folder] + [folder / name for name in owned]:
            for lock, manager in self.LOCK_FILES:
                if (place / lock).is_file():
                    self.logger.debug("The lock file %s names %s.", lock, manager)
                    return manager
        return None

    def _field_manager(self, folder: Path, owned: Sequence[str]) -> Optional[str]:
        """Name the package manager from the ``packageManager`` field of the first ``package.json``.

        Args:
            folder (Path): The folder recognised.
            owned (Sequence[str]): The folders it owns.

        Returns:
            Optional[str]: The part before ``@`` of the field, or ``None``.
        """
        path = folder / owned[0] / self.MARKER
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            self.logger.warning("Cannot read %s: %s.", path, type(error).__name__)
            return None
        value = data.get("packageManager") if isinstance(data, dict) else None
        if isinstance(value, str) and value:
            return value.split("@")[0]
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def describe(self) -> PackDescription:
        """Describe the pack.

        Returns:
            PackDescription: Its id, name, extensions, interface version and toolchains.
        """
        return PackDescription(
            id=self.ID,
            name=self.NAME,
            extensions=list(TypeScriptToolchain.EXTENSIONS),
            interface_version=self.INTERFACE_VERSION,
            toolchains=self.toolchain.names(),
        )

    def recognise(self, folder: Path) -> Optional[PackRecognition]:
        """Recognise TypeScript projects in a folder, writing nothing.

        Args:
            folder (Path): The folder to look in.

        Returns:
            Optional[PackRecognition]: The owned folders and package manager, or ``None``.
        """
        if not folder.is_dir():
            self.logger.debug("%s is not a folder.", folder)
            return None
        owned = self._owned_folders(folder)
        if not owned:
            return None
        manager = self._lock_manager(folder, owned)
        if manager is None:
            manager = self._field_manager(folder, owned)
        self.logger.info("Recognised %d TypeScript folders in %s.", len(owned), folder)
        return PackRecognition(folders=owned, package_manager=manager)

    def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]:
        """List the files of the project skeleton of the default toolchain, without writing any.

        Args:
            config (HarnessConfig): The configuration of the harness.
            folders (Sequence[str]): The folders the pack may write in.

        Returns:
            List[SkeletonFile]: The files to write.
        """
        return self.toolchain_skeleton(config, folders, self.DEFAULT_TOOLCHAIN)

    def toolchain_skeleton(self, config: HarnessConfig, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]:
        """List the files of the project skeleton of one toolchain, without writing any.

        Args:
            config (HarnessConfig): The configuration of the harness.
            folders (Sequence[str]): The folders the pack may write in.
            toolchain (str): The toolchain, one of those of ``describe``.

        Returns:
            List[SkeletonFile]: The files to write.

        Raises:
            SELanguagePackToolchainUnknownError: When the toolchain is not declared.
            SELanguagePackTargetOutsideError: When a folder is not a relative path.
        """
        return self.skeleton_builder.files_of(folders, toolchain)

    def templates_folder(self) -> Path:
        """Give the folder of the pack's templates.

        Returns:
            Path: The ``templates`` folder beside the pack.
        """
        return self.skeleton_builder.template_root()

    def commands(self, toolchain: str) -> List[ToolchainCommand]:
        """List the commands of one toolchain.

        Args:
            toolchain (str): The toolchain, one of those of ``describe``.

        Returns:
            List[ToolchainCommand]: The commands of the toolchain.

        Raises:
            SELanguagePackToolchainUnknownError: When the toolchain is not declared.
        """
        return self.toolchain.commands_of(toolchain)

    def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]:
        """List the commands that check the changed paths.

        Args:
            changed_paths (Sequence[str]): The paths that changed.

        Returns:
            List[ToolchainCommand]: Lint, typecheck and test, or nothing.
        """
        return self.toolchain.checks_of(changed_paths)

    def hook_commands(self, path: str) -> List[ToolchainCommand]:
        """List the commands of the hooks for one file.

        Args:
            path (str): The path of the file.

        Returns:
            List[ToolchainCommand]: Format and lint of a source file, else nothing.
        """
        return self.toolchain.hooks_of(path)

    def ci_steps(self, config: HarnessConfig) -> List[CiStep]:
        """List the steps of the continuous integration.

        Args:
            config (HarnessConfig): The configuration of the harness.

        Returns:
            List[CiStep]: The steps, in order.
        """
        return self.toolchain.steps_of(config)

    def config_files(self) -> List[str]:
        """List the name patterns of the tools' configuration files.

        Returns:
            List[str]: The patterns.
        """
        return list(self.CONFIG_PATTERNS)

    def read_settings(self, file: Path) -> List[PackSetting]:
        """Read the settings of one configuration file.

        Args:
            file (Path): The file to read.

        Returns:
            List[PackSetting]: The settings, or nothing when no reader accepts the file.

        Raises:
            SELanguagePackSettingsUnreadableError: When the file cannot be read.
        """
        for reader in self.readers:
            if reader.accepts(file.name):
                self.logger.debug("Reading %s with %s.", file.name, type(reader).__name__)
                return reader.settings_of(file)
        self.logger.debug("No reader accepts %s.", file.name)
        return []

    def rules(self) -> List[PackRule]:
        """List the rules the pack enforces.

        Returns:
            List[PackRule]: The rules.
        """
        return list(self.RULES)

    def agent_instructions(self, kind: str) -> List[str]:
        """List the instructions the pack gives to an agent.

        Args:
            kind (str): The kind of instructions: ``planner``, ``worker`` or ``reviewer``.

        Returns:
            List[str]: The instructions, none for an unknown kind.
        """
        return list(self.INSTRUCTIONS.get(kind, ()))

    def scan(self, path: str, source: str) -> List[CodeItem]:
        """List the code items of one source file.

        Args:
            path (str): The path of the file.
            source (str): The text of the file.

        Returns:
            List[CodeItem]: The items found.
        """
        return self.scanner.items_of(path, source)

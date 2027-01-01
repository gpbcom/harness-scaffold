from __future__ import annotations

# Standard library imports
import keyword
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.extension.pack.catalog import PackRuleCatalog
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.pack.python.code.item.scanner import PythonCodeItemScanner
from hscaffold.extension.pack.python.code.migration.migration import PythonMigrationReader
from hscaffold.extension.pack.python.code.model.model import PythonModelReader
from hscaffold.extension.pack.python.linter.linter import PythonLinter
from hscaffold.extension.pack.python.recognition.recogniser import PythonRecogniser
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.core.file.enums import CommentStyle
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.extension.pack.code.item.item import CodeItem
from hscaffold.model.extension.pack.code.model.model import CodeModel
from hscaffold.model.extension.pack.description.description import PackDescription
from hscaffold.model.extension.pack.description.style.style import ExtensionCommentStyle
from hscaffold.model.extension.pack.enums import CostClass
from hscaffold.model.extension.pack.exception import (
    SELanguagePackTargetOutsideError,
    SELanguagePackToolchainUnknownError,
)
from hscaffold.model.extension.pack.recognition.recognition import PackRecognition
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.extension.pack.release.artefact.artefact import ReleaseArtefact
from hscaffold.model.extension.pack.rule.rule import PackRule
from hscaffold.model.extension.pack.settings.setting import PackSetting
from hscaffold.model.extension.pack.skeleton.file.file import SkeletonFile
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand
from hscaffold.model.extension.pack.tree.language.language import TreeLanguage


class PythonPack(LanguagePack):
    """The Python language pack: uv, ruff, mypy and pytest by default, Poetry as a variant.

    Attributes:
        ID (ClassVar[str]): ``python``.
        NAME (ClassVar[str]): ``Python``.
        EXTENSIONS (ClassVar[Tuple[str, ...]]): The extensions of Python files.
        COMMENT_STYLES (ClassVar[Dict[str, CommentStyle]]): The comment style of the files the pack writes.
        DEFAULT_TOOLCHAIN (ClassVar[str]): The toolchain ``skeleton`` uses.
        TOOLCHAINS (ClassVar[Dict[str, Dict[str, Tuple[str, ...]]]]): The command lines of each toolchain.
        RELEASE_VERSION_COMMAND (ClassVar[Tuple[str, ...]]): The command that writes a release's version.
        RELEASE_BUILD_COMMAND (ClassVar[Tuple[str, ...]]): The command that builds a package's distributions.
        RELEASE_FILES (ClassVar[Tuple[str, ...]]): The patterns of the distributions built.
        RELEASE_PUBLISH_COMMAND (ClassVar[Tuple[str, ...]]): The command that publishes to an index, without it.
        TOOL_VERSIONS (ClassVar[Dict[str, Dict[str, str]]]): The tool versions of each toolchain's CI steps.
        CI_COMMAND_NAMES (ClassVar[Tuple[str, ...]]): The commands that become CI steps, in order.
        HEAVY_COMMANDS (ClassVar[Tuple[str, ...]]): The commands that are heavy work.
        PYPROJECT_TEMPLATES (ClassVar[Dict[str, str]]): The ``pyproject.toml`` template of each toolchain.
        PACKAGE_TEMPLATE (ClassVar[str]): The template of the package's ``__init__.py``.
        TEST_TEMPLATE (ClassVar[str]): The template of the first test.
        TEST_FILE (ClassVar[str]): The path of the first test, in a folder.
        PACKAGE_FALLBACK (ClassVar[str]): The package name when the project name leaves nothing usable.
        TREE_LANGUAGES (ClassVar[Tuple[TreeLanguage, ...]]): The languages whose syntax trees the pack declares.
        scanner (PythonCodeItemScanner): The scanner of routes, jobs, events and states.
        linter (PythonLinter): The reader of the configuration files of ruff, mypy and ``.editorconfig``.
        catalog(PackRuleCatalog): The rules of the pack and the convention suite that enforces them.
        logger (Logger): Logger instance.

    Notes:
        - The rules come from ``pack.python.rules`` of ``app.yaml``, and the convention suite is written into every
          project folder of the skeleton.
        - The CI steps are the install, lint, typecheck and test commands of the selected toolchain, with no format
          step, since it rewrites files.
        - The configuration files and their settings come from the linter, which reads ruff, mypy and
          ``.editorconfig`` and keeps the line of each setting.
        - Adoption, checks, hooks and instructions come in later tickets: their operations return nothing here.
    """

    ID: ClassVar[str] = "python"
    NAME: ClassVar[str] = "Python"
    EXTENSIONS: ClassVar[Tuple[str, ...]] = (".py",)
    COMMENT_STYLES: ClassVar[Dict[str, CommentStyle]] = {".py": CommentStyle.HASH, ".toml": CommentStyle.HASH}
    DEFAULT_TOOLCHAIN: ClassVar[str] = "default"
    TOOLCHAINS: ClassVar[Dict[str, Dict[str, Tuple[str, ...]]]] = {
        "default": {
            "install": ("uv", "sync"),
            "format": ("uv", "run", "ruff", "format"),
            "lint": ("uv", "run", "ruff", "check"),
            "typecheck": ("uv", "run", "mypy"),
            "test": ("uv", "run", "pytest"),
        },
        "poetry": {
            "install": ("poetry", "install"),
            "format": ("poetry", "run", "ruff", "format"),
            "lint": ("poetry", "run", "ruff", "check"),
            "typecheck": ("poetry", "run", "mypy"),
            "test": ("poetry", "run", "pytest"),
        },
    }
    RELEASE_VERSION_COMMAND: ClassVar[Tuple[str, ...]] = ("uv", "version")
    RELEASE_BUILD_COMMAND: ClassVar[Tuple[str, ...]] = ("uv", "build", "--out-dir", "dist")
    RELEASE_FILES: ClassVar[Tuple[str, ...]] = ("dist/*.tar.gz", "dist/*.whl")
    RELEASE_PUBLISH_COMMAND: ClassVar[Tuple[str, ...]] = ("uv", "publish", "--publish-url")
    TOOL_VERSIONS: ClassVar[Dict[str, Dict[str, str]]] = {
        "default": {"python": "3.11", "uv": "0.12"},
        "poetry": {"python": "3.11", "poetry": "2"},
    }
    CI_COMMAND_NAMES: ClassVar[Tuple[str, ...]] = ("install", "lint", "typecheck", "test")
    HEAVY_COMMANDS: ClassVar[Tuple[str, ...]] = ("install", "typecheck", "test")
    PYPROJECT_TEMPLATES: ClassVar[Dict[str, str]] = {
        "default": "pyproject-default.toml.tpl",
        "poetry": "pyproject-poetry.toml.tpl",
    }
    PACKAGE_TEMPLATE: ClassVar[str] = "package-init.py.tpl"
    TEST_TEMPLATE: ClassVar[str] = "test-project.py.tpl"
    TEST_FILE: ClassVar[str] = "tests/test_project.py"
    PACKAGE_FALLBACK: ClassVar[str] = "project"
    TREE_LANGUAGES: ClassVar[Tuple[TreeLanguage, ...]] = (
        TreeLanguage(id="python", suffixes=[".py", ".pyi"], module="tree_sitter_python", function="language"),
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the pack.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.scanner = PythonCodeItemScanner()
        self.linter = PythonLinter()
        self.catalog = PackRuleCatalog(Path(__file__).resolve().parent)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _selected_toolchain(self, config: HarnessConfig) -> str:
        """Find the toolchain the ``python`` entry of the languages selects.

        Args:
            config (HarnessConfig): The configuration of the harness.

        Returns:
            str: The selected toolchain, the default one when none is selected.
        """
        for language in config.languages:
            if language.id == self.ID and language.toolchain:
                self.logger.debug("The %s entry selects the %s toolchain.", self.ID, language.toolchain)
                return language.toolchain
        self.logger.debug("No toolchain selected for the %s pack, using the default.", self.ID)
        return self.DEFAULT_TOOLCHAIN

    def _unknown_toolchain(self, toolchain: str) -> SELanguagePackToolchainUnknownError:
        """Build the error of an undeclared toolchain.

        Args:
            toolchain (str): The toolchain asked for.

        Returns:
            SELanguagePackToolchainUnknownError: The error to raise.
        """
        names = ", ".join(self.TOOLCHAINS)
        self.logger.debug("Building the unknown toolchain error for %r.", toolchain)
        return SELanguagePackToolchainUnknownError(
            self.ID,
            f"Unknown toolchain {toolchain!r} for the {self.ID} pack.",
            f"Use one of the toolchains {names}.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def describe(self) -> PackDescription:
        """Describe the pack.

        Returns:
            PackDescription: Its id, name, extensions, interface version, toolchains and comment styles.
        """
        return PackDescription(
            id=self.ID,
            name=self.NAME,
            extensions=list(self.EXTENSIONS),
            interface_version=LanguagePack.INTERFACE_VERSION,
            toolchains=list(self.TOOLCHAINS),
            comment_styles=[
                ExtensionCommentStyle(extension=extension, style=style)
                for extension, style in self.COMMENT_STYLES.items()
            ],
        )

    def tree_languages(self) -> List[TreeLanguage]:
        """List the languages whose syntax trees the pack lets the ``structure`` rules query.

        Returns:
            List[TreeLanguage]: A new list holding Python.
        """
        return list(self.TREE_LANGUAGES)

    def code_models(self, path: str, source: str) -> List[CodeModel]:
        """List the models and the migrations of one Python source file.

        Args:
            path (str): The path of the file, relative to the project.
            source (str): The text of the file.

        Returns:
            List[CodeModel]: The models then the migrations, empty for a path that does not end in ``.py``.
        """
        if not path.endswith(".py"):
            self.logger.debug("Skipped %s, which is no Python file.", path)
            return []
        return PythonModelReader().models(path, source) + PythonMigrationReader().columns(path, source)

    def recognise(self, folder: Path) -> Optional[PackRecognition]:
        """Recognise Python projects in a folder, writing nothing.

        Args:
            folder (Path): The folder to look in.

        Returns:
            Optional[PackRecognition]: The owned folders and package manager, or ``None``.
        """
        return PythonRecogniser().recognise(folder)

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
            List[SkeletonFile]: Per folder, in the order of the folders: ``pyproject.toml``,
                the package's ``__init__.py``, the first test, then the files of the convention suite.

        Raises:
            SELanguagePackToolchainUnknownError: When the toolchain is not declared.
            SELanguagePackTargetOutsideError: When a folder is not a relative path.
        """
        if toolchain not in self.PYPROJECT_TEMPLATES:
            self.logger.error("Unknown toolchain %r for the %s pack.", toolchain, self.ID)
            raise self._unknown_toolchain(toolchain)
        package = self.package_name(config)
        checker = RelativePath()
        files: List[SkeletonFile] = []
        for folder in folders:
            if not checker.is_relative(folder, allow_root=True):
                self.logger.error("The folder %r is not a relative path.", folder)
                raise SELanguagePackTargetOutsideError(
                    self.ID,
                    f"The folder {folder!r} is not a relative path.",
                    "Give a folder inside the project.",
                )
            prefix = "" if folder == RelativePath.ROOT else folder + "/"
            files.append(
                SkeletonFile(target_path=prefix + "pyproject.toml", template=self.PYPROJECT_TEMPLATES[toolchain])
            )
            files.append(
                SkeletonFile(
                    target_path=prefix + "src/" + package + "/__init__.py",
                    template=self.PACKAGE_TEMPLATE,
                )
            )
            files.append(SkeletonFile(target_path=prefix + self.TEST_FILE, template=self.TEST_TEMPLATE))
            files.extend(self.catalog.files(prefix))
        self.logger.debug("Listed %d skeleton files for the %s toolchain.", len(files), toolchain)
        return files

    def commands(self, toolchain: str) -> List[ToolchainCommand]:
        """List the commands of one toolchain.

        Args:
            toolchain (str): The toolchain, one of those of ``describe``.

        Returns:
            List[ToolchainCommand]: The five commands, in the order of ``COMMAND_NAMES``.

        Raises:
            SELanguagePackToolchainUnknownError: When the toolchain is not declared.
        """
        if toolchain not in self.TOOLCHAINS:
            self.logger.error("Unknown toolchain %r for the %s pack.", toolchain, self.ID)
            raise self._unknown_toolchain(toolchain)
        lines = self.TOOLCHAINS[toolchain]
        commands = [
            ToolchainCommand(
                name=name,
                arguments=list(lines[name]),
                working_folder=RelativePath.ROOT,
                cost_class=CostClass.HEAVY if name in self.HEAVY_COMMANDS else CostClass.LIGHT,
            )
            for name in self.COMMAND_NAMES
        ]
        self.logger.debug("Listed %d commands for the %s toolchain.", len(commands), toolchain)
        return commands

    def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]:
        """List the commands that check the changed paths.

        Args:
            changed_paths (Sequence[str]): The paths that changed.

        Returns:
            List[ToolchainCommand]: Always empty here.
        """
        return []

    def hook_commands(self, path: str) -> List[ToolchainCommand]:
        """List the commands of the hooks for one file.

        Args:
            path (str): The path of the file.

        Returns:
            List[ToolchainCommand]: Always empty here.
        """
        return []

    def ci_steps(self, config: HarnessConfig) -> List[CiStep]:
        """List the steps of the continuous integration.

        Args:
            config (HarnessConfig): The configuration of the harness.

        Returns:
            List[CiStep]: The install, lint, typecheck and test steps of the selected toolchain, in this order.

        Raises:
            SELanguagePackToolchainUnknownError: When the selected toolchain is not declared.
        """
        toolchain = self._selected_toolchain(config)
        steps = [
            CiStep(
                name=command.name,
                arguments=command.arguments,
                tool_versions=[
                    TextEntry(key=tool, value=pinned) for tool, pinned in self.TOOL_VERSIONS[toolchain].items()
                ],
                working_folder=RelativePath.ROOT,
            )
            for command in self.commands(toolchain)
            if command.name in self.CI_COMMAND_NAMES
        ]
        self.logger.debug("Listed %d CI steps for the %s toolchain.", len(steps), toolchain)
        return steps

    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]:
        """List the commands that write a release's version into the Python manifests.

        Args:
            version (str): The version of the release.
            folders (Sequence[str]): The folders whose manifests take the version.

        Returns:
            List[CiStep]: One ``uv version`` step per folder, in the order of the folders.
        """
        steps = [
            CiStep(
                name="release-version",
                arguments=[*self.RELEASE_VERSION_COMMAND, version],
                working_folder=folder,
            )
            for folder in folders
        ]
        self.logger.debug("Listed %d release version steps.", len(steps))
        return steps

    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]:
        """List the package artefacts a release of the Python projects produces.

        Args:
            config (HarnessConfig): The configuration of the harness.

        Returns:
            List[ReleaseArtefact]: One per ``package`` artefact of the ``python`` pack, in the order of the
                configuration, published only when the artefact names an index.
        """
        entries = config.release.artefacts if config.release else []
        artefacts = [
            ReleaseArtefact(
                name=entry.name,
                kind=ArtefactKind.PACKAGE,
                build=list(self.RELEASE_BUILD_COMMAND),
                working_folder=entry.folder,
                files=list(self.RELEASE_FILES),
                publish=[*self.RELEASE_PUBLISH_COMMAND, entry.publish_to] if entry.publish_to else [],
                publish_to=entry.publish_to,
                credential_key=entry.credential_key,
            )
            for entry in entries
            if entry.kind == ArtefactKind.PACKAGE and entry.pack == self.ID
        ]
        self.logger.debug("Listed %d release artefacts.", len(artefacts))
        return artefacts

    def config_files(self) -> List[str]:
        """List the name patterns of the tools' configuration files.

        Returns:
            List[str]: The patterns of the Python tools' files.
        """
        return self.linter.config_files()

    def read_settings(self, file: Path) -> List[PackSetting]:
        """Read the settings of one configuration file.

        Args:
            file (Path): The file to read.

        Returns:
            List[PackSetting]: Its settings, with the line of each.

        Raises:
            SELanguagePackSettingsUnreadableError: If the file cannot be parsed.
            SELanguagePackSettingsUnsupportedError: If the pack knows the file but has no reader for it.
        """
        return self.linter.read_settings(file)

    def rules(self) -> List[PackRule]:
        """List the rules the pack enforces.

        Returns:
            List[PackRule]: The rules of the catalogue.
        """
        return self.catalog.rules()

    def agent_instructions(self, kind: str) -> List[str]:
        """List the instructions the pack gives to an agent.

        Args:
            kind (str): The kind of instructions.

        Returns:
            List[str]: Always empty here.
        """
        return []

    def scan(self, path: str, source: str) -> List[CodeItem]:
        """List the code items of one source file.

        Args:
            path (str): The path of the file.
            source (str): The text of the file.

        Returns:
            List[CodeItem]: The routes, jobs, events and states of a Python file, or one gap if it cannot be parsed.
        """
        return self.scanner.items_of(path, source)

    def package_name(self, config: HarnessConfig) -> str:
        """Derive the Python package name from the project name.

        Args:
            config (HarnessConfig): The configuration of the harness.

        Returns:
            str: The lower-cased name with each run of other characters as one underscore, ``project`` when
                nothing is left, ``project_`` before a leading digit and ``_`` after a keyword.
        """
        name = re.sub(r"[^a-z0-9]+", "_", config.project.name.lower()).strip("_")
        if not name:
            name = self.PACKAGE_FALLBACK
        if name[0].isdigit():
            name = f"{self.PACKAGE_FALLBACK}_{name}"
        if keyword.iskeyword(name):
            name = f"{name}_"
        self.logger.debug("Derived the package name %s from the project name.", name)
        return name

    def template_path(self, template: str) -> Path:
        """Give the path of one of the pack's templates, without reading it.

        Args:
            template (str): The name of the template.

        Returns:
            Path: The path in the pack's folder of ``conf/templates/pack``.
        """
        return AppConfigFile().templates_of(Path(__file__)) / template

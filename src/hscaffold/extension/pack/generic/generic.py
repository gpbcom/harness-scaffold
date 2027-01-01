from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.extension.pack.generic.proposal.marker.marker import MarkerProposalSource
from hscaffold.extension.pack.generic.proposal.proposal import CommandProposer
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.language.command.config import LanguageCommandConfig
from hscaffold.model.core.config.language.command.set.set import LanguageCommandSet
from hscaffold.model.core.config.language.config import LanguageConfig
from hscaffold.model.core.config.language.enums import LanguageCommand
from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.core.file.enums import CommentStyle
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.extension.pack.code.item.item import CodeItem
from hscaffold.model.extension.pack.description.description import PackDescription
from hscaffold.model.extension.pack.description.style.style import ExtensionCommentStyle
from hscaffold.model.extension.pack.enums import CostClass
from hscaffold.model.extension.pack.exception import SELanguagePackToolchainUnknownError
from hscaffold.model.extension.pack.lack.lack import PackLack
from hscaffold.model.extension.pack.recognition.recognition import PackRecognition
from hscaffold.model.extension.pack.release.artefact.artefact import ReleaseArtefact
from hscaffold.model.extension.pack.rule.rule import PackRule
from hscaffold.model.extension.pack.settings.setting import PackSetting
from hscaffold.model.extension.pack.skeleton.file.file import SkeletonFile
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand
from hscaffold.model.extension.pack.toolchain.proposal.proposal import CommandProposal


class GenericPack(LanguagePack):
    """The generic language pack: it runs the commands the project declares, whatever its language.

    Attributes:
        ID (ClassVar[str]): ``generic``.
        NAME (ClassVar[str]): ``Generic``.
        TAKES_COMMANDS (ClassVar[bool]): ``True``, the commands come from the ``languages`` entry.
        TOOLCHAIN (ClassVar[str]): The only toolchain, ``default``.
        EXTENSIONS (ClassVar[Tuple[str, ...]]): The extensions of the files the pack describes.
        HASH_EXTENSIONS (ClassVar[Tuple[str, ...]]): The extensions whose comments start with a hash.
        HEAVY_COMMANDS (ClassVar[Tuple[str, ...]]): The commands that are heavy work.
        CHECK_NAMES (ClassVar[Tuple[str, ...]]): The commands that check changed paths.
        STEP_NAMES (ClassVar[Tuple[str, ...]]): The commands that become CI steps.
        REPLACEMENTS (ClassVar[Dict[str, str]]): What replaces each undeclared command.
        RELEASE_VERSION_STEP (ClassVar[str]): The name of the step that writes a release's version.
        declared (Optional[LanguageConfig]): The ``languages`` entry of the pack, ``None`` when none is declared.
        logger (Logger): Logger instance.

    Notes:
        - The pack holds no state beyond its entry, calls no network, prints nothing and runs no command.
    """

    ID: ClassVar[str] = "generic"
    NAME: ClassVar[str] = "Generic"
    TAKES_COMMANDS: ClassVar[bool] = True
    TOOLCHAIN: ClassVar[str] = "default"
    EXTENSIONS: ClassVar[Tuple[str, ...]] = (".go", ".rs", ".java", ".kt", ".rb", ".php", ".ex", ".exs", ".cs")
    HASH_EXTENSIONS: ClassVar[Tuple[str, ...]] = (".rb", ".ex", ".exs")
    HEAVY_COMMANDS: ClassVar[Tuple[str, ...]] = ("install", "typecheck", "test")
    CHECK_NAMES: ClassVar[Tuple[str, ...]] = ("lint", "typecheck", "test")
    STEP_NAMES: ClassVar[Tuple[str, ...]] = ("install", "lint", "typecheck", "test")
    REPLACEMENTS: ClassVar[Dict[str, str]] = {
        "install": "nothing is installed",
        "format": "files are left as they are",
        "lint": "the check is skipped",
        "typecheck": "the check is skipped",
        "test": "the check is skipped",
    }
    RELEASE_VERSION_STEP: ClassVar[str] = "release-version"

    def __init__(self, declared: Optional[LanguageConfig] = None, logger: Optional[Logger] = None) -> None:
        """Create the pack.

        Args:
            declared (Optional[LanguageConfig]): The ``languages`` entry of the pack, ``None`` for none.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.declared = declared
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _declared_commands(self) -> Dict[str, LanguageCommandConfig]:
        """Give the declared commands by name.

        Returns:
            Dict[str, LanguageCommandConfig]: The commands of the entry, empty when none is declared.
        """
        if self.declared is None or self.declared.commands is None:
            self.logger.debug("The generic pack declares no command.")
            return {}
        commands = self.declared.commands
        found = {name.value: commands.command_for(name) for name in LanguageCommand}
        return {name: command for name, command in found.items() if command is not None}

    def _commands_of(self, names: Sequence[str]) -> List[ToolchainCommand]:
        """Build the declared commands among some names, in the order of ``COMMAND_NAMES``.

        Args:
            names (Sequence[str]): The names to keep.

        Returns:
            List[ToolchainCommand]: The declared commands of those names.
        """
        declared = self._declared_commands()
        commands = [
            ToolchainCommand(
                name=name,
                arguments=declared[name].arguments,
                working_folder=declared[name].working_folder,
                cost_class=CostClass.HEAVY if name in self.HEAVY_COMMANDS else CostClass.LIGHT,
            )
            for name in self.COMMAND_NAMES
            if name in names and name in declared
        ]
        self.logger.debug("Built %d declared commands.", len(commands))
        return commands

    def _unknown_toolchain(self, toolchain: str) -> SELanguagePackToolchainUnknownError:
        """Build the error of an undeclared toolchain.

        Args:
            toolchain (str): The toolchain asked for.

        Returns:
            SELanguagePackToolchainUnknownError: The error to raise.
        """
        self.logger.debug("Building the unknown toolchain error for %r.", toolchain)
        return SELanguagePackToolchainUnknownError(
            self.ID,
            f"Unknown toolchain {toolchain!r} for the {self.ID} pack.",
            f"Use the toolchain {self.TOOLCHAIN}.",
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
            toolchains=[self.TOOLCHAIN],
            comment_styles=[
                ExtensionCommentStyle(
                    extension=extension,
                    style=CommentStyle.HASH if extension in self.HASH_EXTENSIONS else CommentStyle.SLASH,
                )
                for extension in self.EXTENSIONS
            ],
        )

    def configured(self, config: HarnessConfig) -> LanguagePack:
        """Return a new pack on the entry of the configuration.

        Args:
            config (HarnessConfig): The configuration of the harness.

        Returns:
            LanguagePack: A new pack on the ``generic`` entry of ``languages``, or on none.
        """
        entry = next((item for item in config.languages if item.id == self.ID), None)
        self.logger.debug("Configured a generic pack, with an entry: %s.", entry is not None)
        return GenericPack(entry)

    def lacks(self) -> List[PackLack]:
        """List the commands the entry does not declare, with what replaces each.

        Returns:
            List[PackLack]: One per undeclared name, in the order of ``COMMAND_NAMES``.
        """
        declared = self._declared_commands()
        lacks = [
            PackLack(
                pack=self.ID,
                command=name,
                replacement=self.REPLACEMENTS[name],
                message=f"The {self.ID} pack has no {name} command in harness.yaml: {self.REPLACEMENTS[name]}.",
            )
            for name in self.COMMAND_NAMES
            if name not in declared
        ]
        self.logger.debug("The generic pack lacks %d commands.", len(lacks))
        return lacks

    def propose_commands(self, folder: Path) -> List[CommandProposal]:
        """List the commands found in an existing project, writing nothing.

        Args:
            folder (Path): The folder of the project.

        Returns:
            List[CommandProposal]: What the proposer finds, each with its file and line.
        """
        return CommandProposer().propose(folder)

    def recognise(self, folder: Path) -> Optional[PackRecognition]:
        """Recognise a marker file at the top of a folder.

        Args:
            folder (Path): The folder to look in.

        Returns:
            Optional[PackRecognition]: The root folder with its package manager, or ``None`` without a marker.
        """
        manager = MarkerProposalSource().manager(folder)
        if manager is None:
            self.logger.debug("No marker file in %s.", folder)
            return None
        self.logger.info("Recognised the manager %s.", manager)
        return PackRecognition(folders=["."], package_manager=manager)

    def entry(self, confirmed: Sequence[CommandProposal]) -> LanguageConfig:
        """Build the ``languages`` entry of the confirmed proposals, writing nothing.

        Args:
            confirmed (Sequence[CommandProposal]): The proposals the person confirmed.

        Returns:
            LanguageConfig: The entry, with the first proposal kept for a name given twice, bare for none.
        """
        commands: Dict[str, Dict[str, str]] = {}
        for proposal in confirmed:
            commands.setdefault(
                proposal.name.value,
                {"command": proposal.command, "working-folder": proposal.working_folder},
            )
        if not commands:
            self.logger.debug("No confirmed proposal, the entry is bare.")
            return LanguageConfig(id=self.ID)
        self.logger.info("Built an entry of %d commands.", len(commands))
        return LanguageConfig(id=self.ID, commands=LanguageCommandSet.model_validate(commands))

    def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]:
        """List the files of the project skeleton.

        Args:
            config (HarnessConfig): The configuration of the harness.
            folders (Sequence[str]): The folders the pack may write in.

        Returns:
            List[SkeletonFile]: Always empty here.
        """
        return []

    def commands(self, toolchain: str) -> List[ToolchainCommand]:
        """List the declared commands.

        Args:
            toolchain (str): The toolchain, ``default``.

        Returns:
            List[ToolchainCommand]: The declared commands, in the order of ``COMMAND_NAMES``.

        Raises:
            SELanguagePackToolchainUnknownError: When the toolchain is not ``default``.
        """
        if toolchain != self.TOOLCHAIN:
            self.logger.error("Unknown toolchain %r for the %s pack.", toolchain, self.ID)
            raise self._unknown_toolchain(toolchain)
        return self._commands_of(self.COMMAND_NAMES)

    def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]:
        """List the commands that check the changed paths.

        Args:
            changed_paths (Sequence[str]): The paths that changed.

        Returns:
            List[ToolchainCommand]: The declared checks when a path changed, else none.
        """
        if not changed_paths:
            self.logger.debug("No changed path, no check.")
            return []
        return self._commands_of(self.CHECK_NAMES)

    def hook_commands(self, path: str) -> List[ToolchainCommand]:
        """List the commands of the hooks for one file.

        Args:
            path (str): The path of the file.

        Returns:
            List[ToolchainCommand]: Always empty, a declared command works on the whole project.
        """
        return []

    def ci_steps(self, config: HarnessConfig) -> List[CiStep]:
        """List the steps of the continuous integration.

        Args:
            config (HarnessConfig): The configuration of the harness.

        Returns:
            List[CiStep]: One step per declared command of ``STEP_NAMES``, with no tool version.
        """
        steps = [
            CiStep(name=command.name, arguments=command.arguments, working_folder=command.working_folder)
            for command in self._commands_of(self.STEP_NAMES)
        ]
        self.logger.debug("Listed %d CI steps.", len(steps))
        return steps

    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]:
        """List the command that writes a release's version, as the entry declares it.

        Args:
            version (str): The version of the release.
            folders (Sequence[str]): The folders whose manifests take the version, not used here.

        Returns:
            List[CiStep]: One step in the version command's working folder, or none without a version command.

        Notes:
            - The entry's ``working-folder`` says where the command runs.
        """
        if self.declared is None or self.declared.release is None or self.declared.release.version is None:
            self.logger.debug("The generic pack declares no version command.")
            return []
        step = CiStep(
            name=self.RELEASE_VERSION_STEP,
            arguments=self.declared.release.version_arguments(version),
            working_folder=self.declared.release.version.working_folder,
        )
        self.logger.debug("Listed the version step.")
        return [step]

    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]:
        """List the package artefacts that the entry's commands build and publish.

        Args:
            config (HarnessConfig): The configuration of the harness.

        Returns:
            List[ReleaseArtefact]: One per ``package`` artefact of the ``generic`` pack, in the order declared,
                or none without a build command or a ``release`` section.
        """
        entry = next((item for item in config.languages if item.id == self.ID), None)
        if entry is None or entry.release is None or entry.release.build is None or config.release is None:
            self.logger.debug("The generic pack declares no package to release.")
            return []
        release, build = entry.release, entry.release.build
        artefacts = [
            ReleaseArtefact(
                name=artefact.name,
                kind=ArtefactKind.PACKAGE,
                build=build.arguments,
                working_folder=build.working_folder,
                files=list(release.files),
                publish=release.publish.arguments if release.publish else [],
                publish_to=artefact.publish_to,
                credential_key=artefact.credential_key,
            )
            for artefact in config.release.artefacts
            if artefact.kind is ArtefactKind.PACKAGE and artefact.pack == self.ID
        ]
        self.logger.debug("Listed %d release artefacts.", len(artefacts))
        return artefacts

    def config_files(self) -> List[str]:
        """List the name patterns of the tools' configuration files.

        Returns:
            List[str]: Always empty here.
        """
        return []

    def read_settings(self, file: Path) -> List[PackSetting]:
        """Read the settings of one configuration file.

        Args:
            file (Path): The file to read.

        Returns:
            List[PackSetting]: Always empty here, and the file is not read.
        """
        return []

    def rules(self) -> List[PackRule]:
        """List the rules the pack enforces.

        Returns:
            List[PackRule]: Always empty here.
        """
        return []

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
            List[CodeItem]: Always empty here.
        """
        return []

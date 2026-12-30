from __future__ import annotations

# Standard library imports
import inspect
import shutil
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, Generic, List, Optional, Tuple, TypeVar

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.instruction.reader import InstructionReader
from hscaffold.core.skill.catalog.catalog import HarnessCommandCatalogFile
from hscaffold.extension.adapter.ai.hook import HookMapping
from hscaffold.extension.adapter.ai.layout import RuleLayout
from hscaffold.extension.adapter.ai.output import AgentOutputReader
from hscaffold.extension.adapter.ai.version.factory.factory import ToolVersionProbeFactory
from hscaffold.extension.catalog.provider.provider import ProviderCatalogFile
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.core.skill.catalog.catalog import HarnessCommandCatalog
from hscaffold.model.core.skill.command.command import HarnessCommand
from hscaffold.model.extension.adapter.ai.availability.availability import ToolAvailability
from hscaffold.model.extension.adapter.ai.description.description import AdapterDescription
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.exception import (
    SEAdapterHeadlessUnavailable,
    SEAdapterKindUnsupported,
    SEAdapterScopeUnsupported,
    SEAdapterTierUnknown,
)
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec
from hscaffold.model.extension.catalog.enums import ReasoningLevel
from hscaffold.model.extension.catalog.provider.provider import ProviderCatalog
from hscaffold.model.extension.catalog.setting.setting import ReasoningSetting

OutputReaderT = TypeVar("OutputReaderT", bound=AgentOutputReader)


class AiToolAdapter(ABC, Generic[OutputReaderT]):
    """Interface of an AI coding tool adapter (I-T05-01), with the logic every adapter shares.

    Attributes:
        INTERFACE_VERSION (ClassVar[str]): The interface version the adapter speaks.
        TIERS_KEY (ClassVar[str]): The configuration key that maps the tiers to models.
        ID (ClassVar[str]): The kebab-case id of the adapter, set by each adapter.
        DISPLAY_NAME (ClassVar[str]): The name shown to people, set by each adapter.
        EXECUTABLE (ClassVar[str]): The executable name looked up on ``PATH``, set by each adapter.
        CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): The capabilities the adapter implements.
        CATALOG_PROVIDER (ClassVar[Optional[str]]): The provider whose catalogue the adapter reads, ``None`` to
            keep the adapter's own ``TIER_MODELS``.
        CATALOG_FOLDER (ClassVar[Optional[Path]]): The folder of the catalogues, ``None`` for the packaged ones.
        TIER_MODELS (ClassVar[Dict[AgentTier, str]]): The model of each tier, set only by an adapter with no
            catalogue.
        REASONING_ARGUMENTS (ClassVar[Tuple[str, ...]]): The templates of the arguments that pass a reasoning
            setting, ``{value}`` standing for the setting's value.
        TURN_ARGUMENTS (ClassVar[Tuple[str, ...]]): The templates of the arguments that pass the turn limit,
            ``{value}`` standing for the number of turns.
        REASONING_LACK (ClassVar[Tuple[str, str]]): The replacement and message of the missing reasoning levels,
            ``{name}`` standing for the display name.
        TURN_LACK (ClassVar[Tuple[str, str]]): The replacement and message of the missing turn limit.
        COMMAND_TEMPLATE_OWNER (ClassVar[Tuple[str, ...]]): The folders of the templates of the command skills.
        COMMAND_LACK (ClassVar[Tuple[str, str]]): The replacement and message of a tool with neither skills nor
            custom commands.
        FORBIDDEN_ACTIONS (ClassVar[Tuple[str, ...]]): The actions an agent never takes, set by each adapter.
        VERSION_OPTION (ClassVar[str]): The option that prints the version.
        VERSION_TIMEOUT_S (ClassVar[int]): The time allowed to read the version, in seconds.
        PROJECT_ROOT (ClassVar[str]): The root of the project scope.
        GLOBAL_ROOT (ClassVar[Optional[str]]): The root of the global scope, ``None`` for a tool without one.
        PROJECT_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the project scope holds.
        GLOBAL_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the global scope holds.
        TEMPLATE_VERSION (ClassVar[str]): The version of every template.
        TEMPLATES (ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]]): The kind, name, template id and
            repository-only flag of each file, in order.
        TOOL_FOLDERS (ClassVar[Dict[AiToolScope, Tuple[str, ...]]]): The folders the tool owns at each scope.
        FOLDER_EXCEPTIONS (ClassVar[Dict[AiToolScope, Tuple[str, ...]]]): The paths the engine never writes, at
            each scope.
        KEY_MANAGED_PATHS (ClassVar[Dict[AiToolScope, Tuple[str, ...]]]): The JSON or TOML files merged key by key, at
            each scope.
        INSTRUCTION_PATHS (ClassVar[Tuple[str, ...]]): The instruction files and folders the tool reads.
        INSTRUCTION_GLOBS (ClassVar[Tuple[Tuple[str, str], ...]]): The folders of instruction and agent files, each
            with the pattern of its files.
        LACKS (ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]): The capability, replacement and message
            of each lack.
        CI_LACKS (ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]): The lacks the tool has in CI only.
        TOOL_NAMES (ClassVar[Dict[AgentTool, Tuple[str, ...]]]): The tool's names of each generic tool.
        output_reader (OutputReaderT): The reader of the output of a headless run, set by each adapter.
        executable (str): The executable name or path in use.
        logger (Logger): Logger of the adapter.
        catalog_cache (Optional[ProviderCatalog]): The catalogue read once, ``None`` until it is first read.
        command_catalog (Optional[HarnessCommandCatalog]): The harness commands read once, ``None`` until they are
            first read.

    Notes:
        - **The adapter never writes a file**: it only says what to write and where. The only files it opens are
          the packaged catalogues it reads.
        - An adapter declares its tool in the class variables above, and the base class turns them into the
          answers of the interface: it writes only what its tool does differently.
        - The optional operations ``rule_layout``, ``hook_mapping`` and ``instruction_reader`` return ``None`` unless
          the adapter's tool has the matching file, hooks or instruction files to read.
    """

    INTERFACE_VERSION: ClassVar[str] = "1"
    TIERS_KEY: ClassVar[str] = "ai-tools[].tiers"
    ID: ClassVar[str]
    DISPLAY_NAME: ClassVar[str]
    EXECUTABLE: ClassVar[str]
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]
    CATALOG_PROVIDER: ClassVar[Optional[str]] = None
    CATALOG_FOLDER: ClassVar[Optional[Path]] = None
    TIER_MODELS: ClassVar[Dict[AgentTier, str]] = {}
    REASONING_ARGUMENTS: ClassVar[Tuple[str, ...]] = ()
    TURN_ARGUMENTS: ClassVar[Tuple[str, ...]] = ()
    REASONING_LACK: ClassVar[Tuple[str, str]] = (
        "The tier's model alone, with the provider's default reasoning.",
        "{name} has no setting for a reasoning level, so the level is ignored.",
    )
    TURN_LACK: ClassVar[Tuple[str, str]] = (
        "The engine's time limit, the timeout_s of the request, stands in for the turns.",
        "{name} has no turn limit, so the engine's time limit stands in for it.",
    )
    COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("adapter", "ai", "command")
    COMMAND_LACK: ClassVar[Tuple[str, str]] = (
        "The person runs the harness commands in a terminal, as hscaffold <command>.",
        "{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.",
    )
    FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]
    VERSION_OPTION: ClassVar[str] = "--version"
    VERSION_TIMEOUT_S: ClassVar[int] = 30
    PROJECT_ROOT: ClassVar[str] = "."
    GLOBAL_ROOT: ClassVar[Optional[str]] = None
    PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]] = ()
    GLOBAL_KINDS: ClassVar[Tuple[FileKind, ...]] = ()
    TEMPLATE_VERSION: ClassVar[str] = "1"
    TEMPLATES: ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]] = ()
    TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]] = {}
    FOLDER_EXCEPTIONS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]] = {}
    KEY_MANAGED_PATHS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]] = {}
    INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]] = ()
    INSTRUCTION_GLOBS: ClassVar[Tuple[Tuple[str, str], ...]] = ()
    LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]] = ()
    CI_LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]] = ()
    TOOL_NAMES: ClassVar[Dict[AgentTool, Tuple[str, ...]]] = {}
    output_reader: OutputReaderT

    def __init__(self, executable: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        """Create the adapter.

        Args:
            executable (Optional[str]): A name or a path of the executable, the adapter's default when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.executable: str = executable if executable else self.EXECUTABLE
        self.logger = logger if logger else getLogger(__name__)
        self.catalog_cache: Optional[ProviderCatalog] = None
        self.command_catalog: Optional[HarnessCommandCatalog] = None

    ############################
    # Internal Helpers Methods #
    ############################

    @abstractmethod
    def _target_path(self, kind: FileKind, name: str, scope: ScopeSpec) -> str:
        """Give the path of one file of the tool, relative to the root of the scope.

        Args:
            kind (FileKind): The kind of file.
            name (str): The name of the file.
            scope (ScopeSpec): The scope the file is for.

        Returns:
            str: The relative path.
        """

    @abstractmethod
    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        """Build the headless command that runs one request.

        Args:
            executable (str): The full path of the executable.
            request (AgentRequest): The request to run.
            model (str): The model of the request's tier.

        Returns:
            HeadlessCommand: The command to run.
        """

    def _resolve_executable(self) -> Optional[str]:
        """Find the executable on ``PATH``.

        Returns:
            Optional[str]: The full path, or ``None`` when the executable is missing.
        """
        return shutil.which(self.executable)

    def _unsupported(self, kind: FileKind, scope: ScopeSpec) -> SEAdapterKindUnsupported:
        """Build the error of a kind of file the tool has no file for.

        Args:
            kind (FileKind): The kind asked for.
            scope (ScopeSpec): The scope it was asked for.

        Returns:
            SEAdapterKindUnsupported: The error to raise.
        """
        self.logger.error("Kind %s has no file in %s at %s.", kind.value, self.ID, scope.name.value)
        return SEAdapterKindUnsupported(
            self.ID,
            f"The {self.DISPLAY_NAME} adapter has no file of the {kind.value} kind.",
            "Choose one of the kinds the adapter declares.",
        )

    def _paths_at(self, paths: Dict[AiToolScope, Tuple[str, ...]], scope: AiToolScope, what: str) -> List[str]:
        """Give the paths one table holds for a scope the adapter declares.

        Args:
            paths (Dict[AiToolScope, Tuple[str, ...]]): The table, by scope.
            scope (AiToolScope): The scope asked for.
            what (str): What the paths are, for the log.

        Returns:
            List[str]: A new list of the scope's paths, empty when the table has none.

        Raises:
            SEAdapterScopeUnsupported: When the adapter does not declare the scope.
        """
        self.scope(scope)
        found = list(paths.get(scope, ()))
        self.logger.debug("%d %s for %s at %s.", len(found), what, self.ID, scope.value)
        return found

    def _lacks_of(self, rows: Tuple[Tuple[AdapterCapability, str, str], ...]) -> List[Lack]:
        """Build the lacks of a table.

        Args:
            rows (Tuple[Tuple[AdapterCapability, str, str], ...]): The capability, replacement and message of each
                lack.

        Returns:
            List[Lack]: One new lack per row, in order.
        """
        return [
            Lack(capability=capability, replacement=replacement, message=message)
            for capability, replacement, message in rows
        ]

    def _templates_folder(self) -> Path:
        """Give the folder of the adapter's template files.

        Returns:
            Path: The folder of the adapter's templates in ``conf/templates/`` for a shipped one, else the
                ``templates`` folder beside the module of the adapter's class.
        """
        return AppConfigFile().templates_of(Path(inspect.getfile(type(self))))

    def _templates(self) -> List[Tuple[FileKind, str, str, bool]]:
        """List the kind, name, template id and repository-only flag of each file.

        Returns:
            List[Tuple[FileKind, str, str, bool]]: The rows of ``TEMPLATES``, in order.
        """
        return list(self.TEMPLATES)

    def _tool_names(self, request: AgentRequest) -> List[str]:
        """List the tool's names of the generic tools a request may use.

        Args:
            request (AgentRequest): The request.

        Returns:
            List[str]: The names, each once, in the order of the request's tools.
        """
        names: List[str] = []
        for tool in request.tools:
            for name in self.TOOL_NAMES.get(tool, ()):
                if name not in names:
                    names.append(name)
        self.logger.debug("%s allows %d tool names.", self.ID, len(names))
        return names

    def _headless(self, arguments: List[str], request: AgentRequest, stdin_text: str) -> HeadlessCommand:
        """Build the headless command of a request, run in its worktree with no extra environment.

        Args:
            arguments (List[str]): The executable and its arguments.
            request (AgentRequest): The request.
            stdin_text (str): What to write on the standard input, the prompt or nothing.

        Returns:
            HeadlessCommand: The command.
        """
        return HeadlessCommand(
            arguments=arguments, environment={}, working_folder=request.worktree, stdin_text=stdin_text
        )

    def _files(self, config: HarnessConfig, scope: ScopeSpec) -> List[FileSpec]:
        """List the files to generate for the tool, from ``_templates``.

        Args:
            config (HarnessConfig): The configuration of the harness, not read by the default.
            scope (ScopeSpec): The scope to generate for.

        Returns:
            List[FileSpec]: The files of the kinds the scope holds, in order, without the repository-only ones at
                the global scope.
        """
        is_global = scope.name == AiToolScope.GLOBAL
        specs = [
            FileSpec(
                kind=kind,
                path=self._target_path(kind, name, scope),
                template=template,
                template_version=self.TEMPLATE_VERSION,
                repository_only=repository_only,
            )
            for kind, name, template, repository_only in self._templates()
            if kind in scope.kinds and not (repository_only and is_global)
        ]
        self.logger.debug("%s lists %d files at %s.", self.ID, len(specs), scope.name.value)
        return specs

    def _tier_models(self) -> Dict[AgentTier, str]:
        """Map each tier the tool knows to its model.

        Returns:
            Dict[AgentTier, str]: A copy of the catalogue's tiers, or of ``TIER_MODELS`` without a catalogue.

        Raises:
            SECatalogMissing: When the catalogue file does not exist.
            SECatalogUnreadable: When the catalogue file cannot be read.
            SECatalogUnparsable: When the catalogue file is not YAML.
            SECatalogInvalid: When the catalogue file is not a valid catalogue.
        """
        catalog = self.catalog()
        if catalog is not None:
            self.logger.debug("%s takes its tier models from the %s catalogue.", self.ID, self.CATALOG_PROVIDER)
            return dict(catalog.tiers)
        return dict(self.TIER_MODELS)

    def _reasoning_arguments(self, request: AgentRequest) -> List[str]:
        """Give the arguments that pass the reasoning setting of a request.

        Args:
            request (AgentRequest): The request.

        Returns:
            List[str]: The templates of ``REASONING_ARGUMENTS`` filled in, empty when there is no setting to pass.
        """
        if request.reasoning is None or AdapterCapability.REASONING_LEVELS not in self.CAPABILITIES:
            return []
        setting = self.setting_for_reasoning(request.reasoning)
        if setting is None:
            return []
        self.logger.debug("%s passes the reasoning level %s.", self.ID, request.reasoning.value)
        return [template.format(value=setting.value) for template in self.REASONING_ARGUMENTS]

    def _turn_arguments(self, request: AgentRequest) -> List[str]:
        """Give the arguments that pass the turn limit of a request.

        Args:
            request (AgentRequest): The request.

        Returns:
            List[str]: The templates of ``TURN_ARGUMENTS`` filled in, empty when there is no limit to pass.
        """
        if request.max_turns is None or AdapterCapability.TURN_LIMIT not in self.CAPABILITIES:
            return []
        self.logger.debug("%s passes the turn limit %d.", self.ID, request.max_turns)
        return [template.format(value=str(request.max_turns)) for template in self.TURN_ARGUMENTS]

    def _derived_lack(self, capability: AdapterCapability, row: Tuple[str, str]) -> Lack:
        """Build the lack of a capability from its replacement and message.

        Args:
            capability (AdapterCapability): The missing capability.
            row (Tuple[str, str]): The replacement and the message, with ``{name}`` for the display name.

        Returns:
            Lack: The lack.
        """
        return Lack(capability=capability, replacement=row[0], message=row[1].format(name=self.DISPLAY_NAME))

    def _command_names(self, command: HarnessCommand) -> List[str]:
        """Give the file names of the copies of the skill of one command.

        Args:
            command (HarnessCommand): The command.

        Returns:
            List[str]: The command's name alone by default.
        """
        return [command.name]

    async def _version(self, executable: str) -> Optional[str]:
        """Read the version of the tool through a ``ToolVersionProbe``.

        Args:
            executable (str): The resolved executable.

        Returns:
            Optional[str]: The first non-empty line of the output, or None when it fails or is empty.
        """
        self.logger.debug("Reading the version of %s.", self.DISPLAY_NAME)
        probe = ToolVersionProbeFactory(executable, self.VERSION_OPTION, self.VERSION_TIMEOUT_S).create()
        await probe.execute()
        return probe.version

    ############################
    # Publicly Exposed Methods #
    ############################

    def describe(self) -> AdapterDescription:
        """Describe the adapter.

        Returns:
            AdapterDescription: Its id, name, scopes and capabilities, the capabilities sorted by value.
        """
        return AdapterDescription(
            id=self.ID,
            name=self.DISPLAY_NAME,
            scopes=[spec.name for spec in self.scopes()],
            capabilities=sorted(self.CAPABILITIES, key=lambda capability: capability.value),
        )

    def scopes(self) -> List[ScopeSpec]:
        """List the scopes the tool supports.

        Returns:
            List[ScopeSpec]: The project scope, then the global scope when the tool has one.
        """
        specs = [ScopeSpec(name=AiToolScope.PROJECT, root=self.PROJECT_ROOT, kinds=list(self.PROJECT_KINDS))]
        if self.GLOBAL_ROOT is not None:
            specs.append(ScopeSpec(name=AiToolScope.GLOBAL, root=self.GLOBAL_ROOT, kinds=list(self.GLOBAL_KINDS)))
        self.logger.debug("%s declares %d scopes.", self.ID, len(specs))
        return specs

    def scope(self, name: AiToolScope) -> ScopeSpec:
        """Give the declared spec of one scope.

        Args:
            name (AiToolScope): The scope asked for.

        Returns:
            ScopeSpec: The spec of that scope.

        Raises:
            SEAdapterScopeUnsupported: When the adapter does not declare the scope.
        """
        specs = self.scopes()
        for spec in specs:
            if spec.name == name:
                self.logger.debug("Scope %s of %s resolved.", name.value, self.ID)
                return spec
        supported = ", ".join(spec.name.value for spec in specs)
        self.logger.error("Scope %s is not supported by %s.", name.value, self.ID)
        raise SEAdapterScopeUnsupported(
            self.ID,
            f"The {self.DISPLAY_NAME} adapter does not support the {name.value} scope.",
            f"Use one of its supported scopes: {supported}.",
        )

    def target_path(self, kind: FileKind, name: str, scope: AiToolScope) -> str:
        """Give the path of one file, relative to the root of its scope.

        Args:
            kind (FileKind): The kind of file.
            name (str): The name of the file.
            scope (AiToolScope): The scope the file is for.

        Returns:
            str: The relative path, with ``/`` separators.

        Raises:
            SEAdapterKindUnsupported: When the scope does not hold that kind.
        """
        spec = self.scope(scope)
        if kind not in spec.kinds:
            self.logger.error("Kind %s is not supported by %s at %s.", kind.value, self.ID, scope.value)
            raise SEAdapterKindUnsupported(
                self.ID,
                f"The {self.DISPLAY_NAME} adapter does not write the {kind.value} kind at the {scope.value} scope.",
                "Choose a kind of the scope or another scope.",
            )
        path = self._target_path(kind, name, spec).replace("\\", "/")
        self.logger.debug("Target path of %s %s is %s.", kind.value, name, path)
        return path

    def files(self, config: HarnessConfig, scope: AiToolScope) -> List[FileSpec]:
        """List the files to generate at one scope, without writing any.

        Args:
            config (HarnessConfig): The configuration of the harness.
            scope (AiToolScope): The scope to generate for.

        Returns:
            List[FileSpec]: The files of the adapter, then those of the command skills.

        Raises:
            SEAdapterKindUnsupported: When a file has a kind the scope lacks, or belongs to one repository at
                the global scope.
            SEAdapterScopeUnsupported: When the adapter does not declare the scope.
            SESkillCatalogInvalid: When the catalogue of the harness commands is invalid.
        """
        spec = self.scope(scope)
        specs = [*self._files(config, spec), *self.command_files(scope)]
        for file_spec in specs:
            outside = file_spec.kind not in spec.kinds
            repository_only = file_spec.repository_only and scope == AiToolScope.GLOBAL
            if outside or repository_only:
                self.logger.error("File kind %s refused by %s at %s.", file_spec.kind.value, self.ID, scope.value)
                raise SEAdapterKindUnsupported(
                    self.ID,
                    f"The {file_spec.kind.value} kind cannot be written at the {scope.value} scope "  # noqa: E501
                    f"of the {self.DISPLAY_NAME} adapter.",
                    "Keep what belongs to one repository at the project scope.",
                )
        self.logger.debug("%d files for %s at %s.", len(specs), self.ID, scope.value)
        return specs

    def tool_folders(self, scope: AiToolScope) -> List[str]:
        """List the folders the tool owns entirely, whose every file must be managed or an exception.

        Args:
            scope (AiToolScope): The scope asked for.

        Returns:
            List[str]: The folders of ``TOOL_FOLDERS``, relative to the scope root with ``/``.

        Raises:
            SEAdapterScopeUnsupported: When the adapter does not declare the scope.
        """
        return self._paths_at(self.TOOL_FOLDERS, scope, "tool folders")

    def folder_exceptions(self, scope: AiToolScope) -> List[str]:
        """List the paths the engine never writes and that ``.gitignore`` lists at project scope.

        Args:
            scope (AiToolScope): The scope asked for.

        Returns:
            List[str]: The paths of ``FOLDER_EXCEPTIONS``, relative to the scope root, a trailing ``/`` marking a
                whole folder.

        Raises:
            SEAdapterScopeUnsupported: When the adapter does not declare the scope.
        """
        return self._paths_at(self.FOLDER_EXCEPTIONS, scope, "folder exceptions")

    def key_managed_paths(self, scope: AiToolScope) -> List[str]:
        """List the JSON or TOML settings files whose harness part is merged key by key with the team's keys.

        Args:
            scope (AiToolScope): The scope asked for.

        Returns:
            List[str]: The paths of ``KEY_MANAGED_PATHS``, among those of ``files``.

        Raises:
            SEAdapterScopeUnsupported: When the adapter does not declare the scope.
        """
        return self._paths_at(self.KEY_MANAGED_PATHS, scope, "key-managed paths")

    def instruction_files(self, root: Path) -> List[Path]:
        """List the instruction and agent files the tool already holds, read-only.

        Args:
            root (Path): The folder to look in.

        Returns:
            List[Path]: The existing ones of ``INSTRUCTION_PATHS``, then the files of each folder of
                ``INSTRUCTION_GLOBS``, each folder sorted by name.
        """
        found = [root / name for name in self.INSTRUCTION_PATHS if (root / name).exists()]
        for folder, pattern in self.INSTRUCTION_GLOBS:
            if (root / folder).is_dir():
                files = (item for item in (root / folder).glob(pattern) if item.is_file())
                found.extend(sorted(files, key=lambda path: path.name))
        self.logger.debug("Found %d instruction files of %s.", len(found), self.ID)
        return found

    def rule_layout(self) -> Optional[RuleLayout]:
        """Give the layout of the tool's rules.

        Returns:
            Optional[RuleLayout]: The layout, ``None`` when the tool has no file the rules go in.
        """
        return None

    def hook_mapping(self) -> Optional[HookMapping]:
        """Give the mapping between the tool and the hooks.

        Returns:
            Optional[HookMapping]: The mapping, ``None`` when the adapter has no hooks.
        """
        return None

    def instruction_reader(self) -> Optional[InstructionReader]:
        """Give the reader of the tool's instruction files.

        Returns:
            Optional[InstructionReader]: The reader, ``None`` when the adapter reads no instruction file.
        """
        return None

    def catalog(self) -> Optional[ProviderCatalog]:
        """Give the model catalogue of the adapter's provider, read once.

        Returns:
            Optional[ProviderCatalog]: The catalogue, ``None`` when the adapter has no ``CATALOG_PROVIDER``.

        Raises:
            SECatalogMissing: When the catalogue file does not exist.
            SECatalogUnreadable: When the catalogue file cannot be read.
            SECatalogUnparsable: When the catalogue file is not YAML.
            SECatalogInvalid: When the catalogue file is not a valid catalogue.
        """
        if self.CATALOG_PROVIDER is None:
            return None
        if self.catalog_cache is None:
            self.logger.debug("Reading the %s catalogue.", self.CATALOG_PROVIDER)
            self.catalog_cache = ProviderCatalogFile(self.CATALOG_FOLDER).read(self.CATALOG_PROVIDER)
        return self.catalog_cache

    def setting_for_reasoning(self, level: ReasoningLevel) -> Optional[ReasoningSetting]:
        """Give the provider's own setting for a reasoning level.

        Args:
            level (ReasoningLevel): The level asked for.

        Returns:
            Optional[ReasoningSetting]: The setting, ``None`` when the catalogue has no setting for the level.

        Raises:
            SECatalogMissing: When the catalogue file does not exist.
            SECatalogUnreadable: When the catalogue file cannot be read.
            SECatalogUnparsable: When the catalogue file is not YAML.
            SECatalogInvalid: When the catalogue file is not a valid catalogue.
        """
        catalog = self.catalog()
        if catalog is None or catalog.reasoning_kind is None or level not in catalog.reasoning:
            self.logger.warning("%s has no setting for the reasoning level %s.", self.ID, level.value)
            return None
        return ReasoningSetting(level=level, kind=catalog.reasoning_kind, value=catalog.reasoning[level])

    def commands(self) -> HarnessCommandCatalog:
        """Give the catalogue of the harness commands, read once.

        Returns:
            HarnessCommandCatalog: The commands, in catalogue order.

        Raises:
            SESkillCatalogInvalid: When the catalogue of the harness commands is invalid.
        """
        if self.command_catalog is None:
            self.logger.debug("Reading the harness commands for %s.", self.ID)
            self.command_catalog = HarnessCommandCatalogFile().read()
        return self.command_catalog

    def command_form(self) -> Optional[FileKind]:
        """Give the form the tool offers for the harness commands.

        Returns:
            Optional[FileKind]: ``SKILL``, otherwise ``COMMAND``, each only when the adapter has the capability and
                the kind at the project scope, otherwise ``None``.
        """
        forms = (
            (AdapterCapability.SKILLS, FileKind.SKILL),
            (AdapterCapability.COMMANDS, FileKind.COMMAND),
        )
        for capability, kind in forms:
            if capability in self.CAPABILITIES and kind in self.PROJECT_KINDS:
                self.logger.debug("%s offers the harness commands as %s files.", self.ID, kind.value)
                return kind
        self.logger.debug("%s offers no form for the harness commands.", self.ID)
        return None

    def command_templates(self) -> List[Template]:
        """List the templates of the command skills.

        Returns:
            List[Template]: One template per copy of each person command, empty when the tool has no command form.

        Raises:
            SESkillCatalogInvalid: When the catalogue of the harness commands is invalid.
        """
        if self.command_form() is None:
            return []
        folder = AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER)
        found = [
            Template(id=f"{self.ID}-command-{copy}", version=self.TEMPLATE_VERSION, path=folder / f"{command.name}.md")
            for command in self.commands().person_commands()
            for copy in self._command_names(command)
        ]
        self.logger.debug("%s holds %d command templates.", self.ID, len(found))
        return found

    def command_files(self, scope: AiToolScope) -> List[FileSpec]:
        """List the files of the command skills at one scope.

        Args:
            scope (AiToolScope): The scope to generate for.

        Returns:
            List[FileSpec]: One file per copy of each person command, empty when the tool has no command form or
                the scope does not hold it.

        Raises:
            SEAdapterScopeUnsupported: When the adapter does not declare the scope.
            SESkillCatalogInvalid: When the catalogue of the harness commands is invalid.
        """
        kinds = self.scope(scope).kinds
        form = self.command_form()
        if form is None or form not in kinds:
            self.logger.debug("%s lists no command file at %s.", self.ID, scope.value)
            return []
        specs = [
            FileSpec(
                kind=form,
                path=self.target_path(form, copy, scope),
                template=f"{self.ID}-command-{copy}",
                template_version=self.TEMPLATE_VERSION,
                repository_only=False,
            )
            for command in self.commands().person_commands()
            for copy in self._command_names(command)
        ]
        self.logger.debug("%s lists %d command files at %s.", self.ID, len(specs), scope.value)
        return specs

    def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]:
        """List the paths of the copies of the skill of one command, listed in the catalogue or not.

        Args:
            command (HarnessCommand): The command.
            scope (AiToolScope): The scope the files are for.

        Returns:
            List[str]: The relative paths, empty when the tool has no command form or the scope does not hold it.

        Raises:
            SEAdapterScopeUnsupported: When the adapter does not declare the scope.
        """
        kinds = self.scope(scope).kinds
        form = self.command_form()
        if form is None or form not in kinds:
            self.logger.debug("%s has no path for %s at %s.", self.ID, command.name, scope.value)
            return []
        paths = [self.target_path(form, copy, scope) for copy in self._command_names(command)]
        self.logger.debug("%s has %d paths for %s.", self.ID, len(paths), command.name)
        return paths

    def templates(self) -> List[Template]:
        """List the templates of the adapter.

        Returns:
            List[Template]: The templates of the command skills by default.

        Raises:
            SESkillCatalogInvalid: When the catalogue of the harness commands is invalid.

        Notes:
            - An adapter with templates of its own returns them followed by ``command_templates``, each id once.
        """
        return self.command_templates()

    def lacks(self) -> List[Lack]:
        """List what the tool lacks and what replaces it.

        Returns:
            List[Lack]: One lack per row of ``LACKS``, then the reasoning-levels and turn-limit lacks when the
                capability is neither implemented nor already a row, then the skills lack when the tool has no
                command form and no row for it.
        """
        found = self._lacks_of(self.LACKS)
        listed = {lack.capability for lack in found}
        rows = (
            (AdapterCapability.REASONING_LEVELS, self.REASONING_LACK),
            (AdapterCapability.TURN_LIMIT, self.TURN_LACK),
        )
        for capability, row in rows:
            if capability not in self.CAPABILITIES and capability not in listed:
                self.logger.warning("The %s adapter lacks %s.", self.ID, capability.value)
                found.append(self._derived_lack(capability, row))
        if self.command_form() is None and AdapterCapability.SKILLS not in listed:
            self.logger.warning("The %s adapter has no form for the harness commands.", self.ID)
            found.append(self._derived_lack(AdapterCapability.SKILLS, self.COMMAND_LACK))
        return found

    def lacks_for(self, request: AgentRequest) -> List[Lack]:
        """List the lacks one request meets.

        Args:
            request (AgentRequest): The request.

        Returns:
            List[Lack]: The reasoning-levels lack when the level cannot be set, then the turn-limit lack when the
                turns cannot be limited, empty for a request with neither.
        """
        found: List[Lack] = []
        if request.reasoning is not None and (
            AdapterCapability.REASONING_LEVELS not in self.CAPABILITIES
            or self.setting_for_reasoning(request.reasoning) is None
        ):
            self.logger.warning("%s ignores the reasoning level %s.", self.ID, request.reasoning.value)
            found.append(self._derived_lack(AdapterCapability.REASONING_LEVELS, self.REASONING_LACK))
        if request.max_turns is not None and AdapterCapability.TURN_LIMIT not in self.CAPABILITIES:
            self.logger.warning("%s has no turn limit, so %d turns are not passed.", self.ID, request.max_turns)
            found.append(self._derived_lack(AdapterCapability.TURN_LIMIT, self.TURN_LACK))
        return found

    def ci_lacks(self) -> List[Lack]:
        """List what the tool lacks in CI, apart from ``lacks``.

        Returns:
            List[Lack]: One lack per row of ``CI_LACKS``.
        """
        return self._lacks_of(self.CI_LACKS)

    def capability_gaps(self) -> List[AdapterCapability]:
        """List the capabilities that are neither implemented nor replaced.

        Returns:
            List[AdapterCapability]: The gaps, sorted by value.
        """
        replaced = {lack.capability for lack in self.lacks()}
        gaps = sorted(
            (capability for capability in AdapterCapability if capability not in self.CAPABILITIES | replaced),
            key=lambda capability: capability.value,
        )
        for gap in gaps:
            self.logger.warning("The %s adapter has a gap in %s.", self.ID, gap.value)
        return gaps

    def model_for_tier(self, tier: AgentTier) -> str:
        """Give the model of one tier.

        Args:
            tier (AgentTier): The tier asked for.

        Returns:
            str: The model.

        Raises:
            SEAdapterTierUnknown: When the tool has no model for the tier.
        """
        models = self._tier_models()
        if tier not in models:
            self.logger.error("Tier %s is unknown to %s.", tier.value, self.ID)
            raise SEAdapterTierUnknown(
                self.ID,
                f"The {self.DISPLAY_NAME} adapter has no model for the {tier.value} tier.",
                f"Set the tier under {self.TIERS_KEY}.",
            )
        return models[tier]

    def headless_command(self, request: AgentRequest) -> HeadlessCommand:
        """Build the headless command of one request.

        Args:
            request (AgentRequest): The request to run.

        Returns:
            HeadlessCommand: The command to run.

        Raises:
            SEAdapterHeadlessUnavailable: When the tool has no headless mode or is not installed.
        """
        if AdapterCapability.HEADLESS not in self.CAPABILITIES:
            self.logger.error("%s has no headless mode.", self.ID)
            raise SEAdapterHeadlessUnavailable(
                self.ID,
                f"The {self.DISPLAY_NAME} adapter has no headless mode.",
                "Use another tool for this work, or see the lack of the adapter.",
            )
        path = self._resolve_executable()
        if path is None:
            self.logger.error("The executable %s of %s was not found.", self.executable, self.ID)
            raise SEAdapterHeadlessUnavailable(
                self.ID,
                f"The {self.DISPLAY_NAME} executable {self.executable} was not found.",
                f"Install {self.DISPLAY_NAME} and sign in.",
            )
        return self._headless_command(path, request, self.model_for_tier(request.tier))

    def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        """Read the output of a headless run with the adapter's reader.

        Args:
            stdout (str): The standard output of the tool.
            stderr (str): The standard error of the tool, never logged.
            exit_code (int): The exit code of the tool.

        Returns:
            AgentOutput: The text, result and tokens.

        Raises:
            SEAdapterOutputUnreadable: When the output holds no result in the form asked.
        """
        return self.output_reader.read(stdout, stderr, exit_code)

    def forbidden_actions(self) -> List[str]:
        """List the generic actions the generated permissions and guard refuse.

        Returns:
            List[str]: A copy of the forbidden actions.
        """
        return list(self.FORBIDDEN_ACTIONS)

    async def check_available(self) -> ToolAvailability:
        """Check that the tool is installed.

        Returns:
            ToolAvailability: Whether it is installed, its version when readable and its headless mode.
        """
        path = self._resolve_executable()
        if path is None:
            self.logger.warning("The executable %s of %s was not found.", self.executable, self.ID)
            return ToolAvailability(installed=False)
        version: Optional[str]
        try:
            version = await self._version(path)
        except OSError as error:
            self.logger.warning("The version of %s cannot be read: %s.", self.ID, type(error).__name__)
            version = None
        return ToolAvailability(
            installed=True,
            version=version,
            headless=AdapterCapability.HEADLESS in self.CAPABILITIES,
        )

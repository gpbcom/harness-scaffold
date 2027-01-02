from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple, Union

# Third-party imports
import yaml

# First-party imports
from hscaffold.core.instruction.reader import InstructionReader
from hscaffold.extension.adapter.ai.opencode.instruction.reader import OpenCodeInstructionReader
from hscaffold.extension.adapter.ai.opencode.output.output import OpenCodeOutputReader
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.catalog.provider.provider import ProviderCatalogFile
from hscaffold.model.core.agent.definition.definition import AgentDefinition
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.extension.adapter.ai.run.enums import AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec
from hscaffold.model.extension.catalog.provider.provider import ProviderCatalog


class OpenCodeAdapter(AiToolAdapter[OpenCodeOutputReader]):
    """The adapter of OpenCode, which runs any provider's API or a local model and writes nothing itself.

    Attributes:
        ID (ClassVar[str]): ``opencode``.
        DISPLAY_NAME (ClassVar[str]): ``OpenCode``.
        EXECUTABLE (ClassVar[str]): ``opencode``.
        CATALOG_PROVIDER (ClassVar[Optional[str]]): ``opencode``, the catalogue read when no provider is named.
        CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): The instructions, agents, commands, permissions,
            headless runs and tiers.
        GLOBAL_ROOT (ClassVar[Optional[str]]): The root of the global scope.
        PROJECT_FOLDER (ClassVar[str]): The folder of the tool files at the project scope.
        INSTRUCTIONS_FILE (ClassVar[str]): The instructions file.
        CONFIG_FILE (ClassVar[str]): The configuration file, which holds the permissions.
        PROJECT_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the project scope holds.
        GLOBAL_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the global scope holds.
        TEMPLATES (ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]]): The kind, name, template id and
            repository-only flag of each file that no pack holds.
        AGENT_MODE (ClassVar[str]): The mode of an agent file, a sub-agent of another agent.
        AGENT_DENIALS (ClassVar[Tuple[Tuple[str, FrozenSet[AgentTool]], ...]]): The permissions of an agent file,
            each with the generic tools that need it, denied to an agent that has none of them.
        TOOL_FOLDERS (ClassVar[Dict[AiToolScope, Tuple[str, ...]]]): None, the tool owns no whole folder.
        FOLDER_EXCEPTIONS (ClassVar[Dict[AiToolScope, Tuple[str, ...]]]): None.
        KEY_MANAGED_PATHS (ClassVar[Dict[AiToolScope, Tuple[str, ...]]]): ``opencode.json`` at the project scope.
        INSTRUCTION_PATHS (ClassVar[Tuple[str, ...]]): ``AGENTS.md``.
        INSTRUCTION_GLOBS (ClassVar[Tuple[Tuple[str, str], ...]]): The agents of ``.opencode/agent``.
        TOOL_NAMES (ClassVar[Dict[AgentTool, Tuple[str, ...]]]): None, as no tool list is passed.
        RUN_COMMAND (ClassVar[str]): The sub-command of a headless run.
        FORMAT_OPTIONS (ClassVar[Tuple[str, str]]): The option and value that ask for JSON events.
        MODEL_OPTION (ClassVar[str]): The option that sets the model, as ``<provider>/<model>``.
        AUTO_OPTION (ClassVar[str]): The option that approves what the permissions do not deny.
        EDITING_TOOLS (ClassVar[FrozenSet[AgentTool]]): The tools whose request is approved automatically.
        VERSION_TIMEOUT_S (ClassVar[int]): The time allowed to read the version, in seconds.
        FORBIDDEN_ACTIONS (ClassVar[Tuple[str, ...]]): The actions an agent never takes.
        LACKS (ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]): The skills, hooks, tool limits,
            structured output and rate-limit answer.
        TIER_LACK (ClassVar[Tuple[str, str]]): The replacement and message of the tiers of a run with no named
            provider, ``{name}`` standing for the display name.
        provider (Optional[str]): The named provider of the models, ``None`` when none is named.
        output_reader (OpenCodeOutputReader): The reader of the output of a headless run.
        logger (Logger): Logger instance.

    Notes:
        - ``instruction_reader`` gives the ``OpenCodeInstructionReader``, whose ``setting_reader`` reads
          ``opencode.json``.
        - The tool limits lack is about a headless run: an agent file still denies the editing and the shell to an
          agent whose tools have none of them, in the ``permission`` field of its front matter.
        - An agent file names no model, as the ``opencode`` catalogue holds only the model OpenCode is configured to
          use.
        - The reasoning levels and the turn limit are neither capabilities nor rows of ``LACKS``, so the base reports
          both as lacks.
        - A run adds no environment variable: OpenCode reads the credential it already holds.
    """

    ID: ClassVar[str] = "opencode"
    DISPLAY_NAME: ClassVar[str] = "OpenCode"
    EXECUTABLE: ClassVar[str] = "opencode"
    CATALOG_PROVIDER: ClassVar[Optional[str]] = "opencode"
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(
        {
            AdapterCapability.INSTRUCTIONS,
            AdapterCapability.AGENTS,
            AdapterCapability.COMMANDS,
            AdapterCapability.PERMISSIONS,
            AdapterCapability.HEADLESS,
            AdapterCapability.TIERS,
        }
    )
    GLOBAL_ROOT: ClassVar[Optional[str]] = "~/.config/opencode"
    PROJECT_FOLDER: ClassVar[str] = ".opencode"
    INSTRUCTIONS_FILE: ClassVar[str] = "AGENTS.md"
    CONFIG_FILE: ClassVar[str] = "opencode.json"
    PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]] = (
        FileKind.INSTRUCTIONS,
        FileKind.AGENT,
        FileKind.COMMAND,
        FileKind.PERMISSIONS,
    )
    GLOBAL_KINDS: ClassVar[Tuple[FileKind, ...]] = (
        FileKind.INSTRUCTIONS,
        FileKind.AGENT,
        FileKind.COMMAND,
    )
    TEMPLATES: ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]] = (
        (FileKind.INSTRUCTIONS, "agents", "opencode-instructions", False),
        (FileKind.PERMISSIONS, "opencode", "opencode-permissions", True),
    )
    AGENT_MODE: ClassVar[str] = "subagent"
    AGENT_DENIALS: ClassVar[Tuple[Tuple[str, FrozenSet[AgentTool]], ...]] = (
        ("edit", frozenset({AgentTool.EDIT, AgentTool.WRITE})),
        ("bash", frozenset({AgentTool.SHELL})),
    )
    TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]] = {}
    FOLDER_EXCEPTIONS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]] = {}
    KEY_MANAGED_PATHS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]] = {AiToolScope.PROJECT: ("opencode.json",)}
    INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]] = ("AGENTS.md",)
    INSTRUCTION_GLOBS: ClassVar[Tuple[Tuple[str, str], ...]] = ((".opencode/agent", "*.md"),)
    TOOL_NAMES: ClassVar[Dict[AgentTool, Tuple[str, ...]]] = {}
    RUN_COMMAND: ClassVar[str] = "run"
    FORMAT_OPTIONS: ClassVar[Tuple[str, str]] = ("--format", "json")
    MODEL_OPTION: ClassVar[str] = "--model"
    AUTO_OPTION: ClassVar[str] = "--auto"
    EDITING_TOOLS: ClassVar[FrozenSet[AgentTool]] = frozenset({AgentTool.EDIT, AgentTool.WRITE, AgentTool.SHELL})
    VERSION_TIMEOUT_S: ClassVar[int] = 10
    FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]] = (
        "git commit",
        "git merge",
        "git rebase",
        "git stash",
        "git reset",
        "git push",
    )
    LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]] = (
        (
            AdapterCapability.SKILLS,
            "The harness commands are written as OpenCode custom commands.",
            "OpenCode is not given skills by this adapter.",
        ),
        (
            AdapterCapability.HOOKS,
            "The permissions of opencode.json and the engine's own checks of each run.",
            "OpenCode is not given hooks by this adapter.",
        ),
        (
            AdapterCapability.TOOL_LIMITS,
            "The permissions of opencode.json deny the forbidden actions.",
            "OpenCode takes no list of allowed tools on its command line.",
        ),
        (
            AdapterCapability.STRUCTURED_OUTPUT,
            "The orchestrator reads the events of opencode run --format json and takes the last text as the answer.",
            "OpenCode cannot hold its answer to a JSON schema.",
        ),
        (
            AdapterCapability.RATE_LIMIT_ANSWER,
            "A rate-limited run ends as a failed run, and no hold is reported from the tool.",
            "OpenCode does not tell a rate-limit answer. A rate-limited run ends as a failed run, "
            "and no hold is reported from the tool.",
        ),
    )
    TIER_LACK: ClassVar[Tuple[str, str]] = (
        "Every tier runs on the model OpenCode is configured to use.",
        "{name} is given no model when no provider is named, so the tiers do not choose one.",
    )

    def __init__(
        self, executable: Optional[str] = None, provider: Optional[str] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the adapter.

        Args:
            executable (Optional[str]): The executable to run, looked up on ``PATH`` by default.
            provider (Optional[str]): The provider of the models, none when ``None`` or blank.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(executable)
        self.logger = logger if logger else getLogger(__name__)
        self.provider: Optional[str] = (provider or "").strip() or None
        self.output_reader = OpenCodeOutputReader()

    ############################
    # Internal Helpers Methods #
    ############################

    def _target_path(self, kind: FileKind, name: str, scope: ScopeSpec) -> str:
        """Give the path of one file below the root of its scope.

        Args:
            kind (FileKind): The kind of file.
            name (str): The name of the file.
            scope (ScopeSpec): The scope the file is for.

        Returns:
            str: The relative path.

        Raises:
            SEAdapterKindUnsupported: When OpenCode has no file of that kind.
        """
        prefix = f"{self.PROJECT_FOLDER}/" if scope.name == AiToolScope.PROJECT else ""
        match kind:
            case FileKind.INSTRUCTIONS:
                path = self.INSTRUCTIONS_FILE
            case FileKind.AGENT:
                path = f"{prefix}agent/{name}.md"
            case FileKind.COMMAND:
                path = f"{prefix}command/{name}.md"
            case FileKind.PERMISSIONS:
                path = self.CONFIG_FILE
            case _:
                raise self._unsupported(kind, scope)
        self.logger.debug("OpenCode path of %s %s is %s.", kind.value, name, path)
        return path

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        """Build the command of one headless run.

        Args:
            executable (str): The resolved executable.
            request (AgentRequest): The request.
            model (str): The model of the request's tier.

        Returns:
            HeadlessCommand: The ``opencode run`` command, with the prompt last and nothing on its standard input.
        """
        arguments = [executable, self.RUN_COMMAND, *self.FORMAT_OPTIONS]
        if self.provider is not None:
            arguments.extend([self.MODEL_OPTION, f"{self.provider}/{model}"])
        approved = not self.EDITING_TOOLS.isdisjoint(request.tools)
        if approved:
            arguments.append(self.AUTO_OPTION)
        arguments.append(request.prompt)
        self.logger.debug(
            "OpenCode command built, model named %s, approved automatically %s.", self.provider is not None, approved
        )
        return self._headless(arguments, request, "")

    ############################
    # Publicly Exposed Methods #
    ############################

    def instruction_reader(self) -> Optional[InstructionReader]:
        """Give the reader of the instruction files of the tool.

        Returns:
            Optional[InstructionReader]: A new ``OpenCodeInstructionReader``.
        """
        return OpenCodeInstructionReader()

    def catalog(self) -> Optional[ProviderCatalog]:
        """Give the model catalogue of the named provider, read once.

        Returns:
            Optional[ProviderCatalog]: The catalogue of the named provider, the ``opencode`` one when none is named.

        Raises:
            SECatalogMissing: When the catalogue file does not exist.
            SECatalogUnreadable: When the catalogue file cannot be read.
            SECatalogUnparsable: When the catalogue file is not YAML.
            SECatalogInvalid: When the catalogue file is not a valid catalogue.
        """
        provider = self.provider or self.CATALOG_PROVIDER
        if provider is None:
            return None
        if self.catalog_cache is None:
            self.logger.debug("Reading the %s catalogue.", provider)
            self.catalog_cache = ProviderCatalogFile(self.CATALOG_FOLDER).read(provider)
        return self.catalog_cache

    def render_agent(self, agent: AgentDefinition) -> str:
        """Write the agent file of one kind, in OpenCode's front matter.

        Args:
            agent (AgentDefinition): The agent of the pack.

        Returns:
            str: The description, the sub-agent mode and the denied permissions, if any, then the body.
        """
        front: Dict[str, Union[str, Dict[str, str]]] = {"description": agent.description, "mode": self.AGENT_MODE}
        denied = {name: "deny" for name, tools in self.AGENT_DENIALS if tools.isdisjoint(agent.tools)}
        if denied:
            front["permission"] = denied
        header = yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=self.FRONT_MATTER_WIDTH_CHARS)
        self.logger.debug("Rendered the %s agent for %s, %d denials.", agent.kind.value, self.ID, len(denied))
        return f"---\n{header}---\n\n{self.agent_body(agent)}"

    def lacks_for(self, request: AgentRequest) -> List[Lack]:
        """List the lacks one request meets.

        Args:
            request (AgentRequest): The request.

        Returns:
            List[Lack]: The lacks of the base, then the tiers lack when no provider is named.
        """
        found = super().lacks_for(request)
        if self.provider is None:
            self.logger.warning("%s ignores the tier %s as no provider is named.", self.ID, request.tier.value)
            found.append(self._derived_lack(AdapterCapability.TIERS, self.TIER_LACK))
        return found

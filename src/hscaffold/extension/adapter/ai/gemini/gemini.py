from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple, Union

# Third-party imports
import yaml

# First-party imports
from hscaffold.core.instruction.reader import InstructionReader
from hscaffold.extension.adapter.ai.gemini.hook.mapping import GeminiHookMapping
from hscaffold.extension.adapter.ai.gemini.instruction.reader import GeminiInstructionReader
from hscaffold.extension.adapter.ai.gemini.output.output import GeminiOutputReader
from hscaffold.extension.adapter.ai.gemini.rule.layout import GeminiRuleLayout
from hscaffold.extension.adapter.ai.hook import HookMapping
from hscaffold.extension.adapter.ai.layout import RuleLayout
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.agent.definition.definition import AgentDefinition
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.enums import AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec


class GeminiAdapter(AiToolAdapter[GeminiOutputReader]):
    """The adapter of Gemini CLI, which says what to write and where, and writes nothing itself.

    Attributes:
        ID (ClassVar[str]): ``gemini``.
        DISPLAY_NAME (ClassVar[str]): ``Gemini CLI``.
        EXECUTABLE (ClassVar[str]): ``gemini``.
        CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): Every capability but the structured output, the
            reasoning levels, the turn limit, the skill invocation, the rate-limit answer and the five desktop
            capabilities.
        GLOBAL_ROOT (ClassVar[Optional[str]]): The root of the global scope.
        TOOL_FOLDER (ClassVar[str]): The folder of the tool files at the project scope.
        INSTRUCTIONS_FILE (ClassVar[str]): The instructions file.
        SETTINGS_FILE (ClassVar[str]): The settings file, which holds the hooks and the permissions.
        PROJECT_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the project scope holds.
        GLOBAL_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the global scope holds.
        SCOPE_PRECEDENCE (ClassVar[Tuple[AiToolScope, ...]]): The order the scopes are read in, the first winning.
        TEMPLATES (ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]]): The kind, name, template id and
            repository-only flag of each file the adapter writes itself. The agents and the skills come from the
            neutral packs.
        TOOL_FOLDERS (ClassVar[Dict[AiToolScope, Tuple[str, ...]]]): ``.gemini`` at the project scope.
        KEY_MANAGED_PATHS (ClassVar[Dict[AiToolScope, Tuple[str, ...]]]): ``.gemini/settings.json`` at the
            project scope.
        INSTRUCTION_PATHS (ClassVar[Tuple[str, ...]]): ``GEMINI.md`` and ``.gemini/GEMINI.md``.
        INSTRUCTION_GLOBS (ClassVar[Tuple[Tuple[str, str], ...]]): The agents of ``.gemini/agents``.
        CATALOG_PROVIDER (ClassVar[Optional[str]]): ``google``, whose catalogue gives the model of each tier.
        TOOL_NAMES (ClassVar[Dict[AgentTool, Tuple[str, ...]]]): The Gemini CLI tools of each agent tool.
        PROMPT_OPTION (ClassVar[str]): The option that gives the prompt.
        MODEL_OPTION (ClassVar[str]): The option that sets the model.
        OUTPUT_FORMAT_OPTION (ClassVar[str]): The option that sets the output format.
        OUTPUT_FORMAT (ClassVar[str]): The output format asked for.
        ALLOWED_TOOLS_OPTION (ClassVar[str]): The option that lists the allowed tools.
        VERSION_TIMEOUT_S (ClassVar[int]): The time allowed to read the version, in seconds.
        FORBIDDEN_ACTIONS (ClassVar[Tuple[str, ...]]): The actions an agent never takes.
        LACKS (ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]): The structured output and the rate-limit
            answer.
        output_reader (GeminiOutputReader): The reader of the output of a headless run.
        logger (Logger): Logger instance.

    Notes:
        - ``instruction_reader`` gives the ``GeminiInstructionReader``, which follows the ``@path`` includes.
        - The thinking budget of each reasoning level is in the ``google`` catalogue, but the Gemini CLI has no
          option to pass it, nor a turn limit, so the base reports both as lacks.
        - Gemini CLI has no setting to leave a skill to the person, so the base reports that lack too.
        - No desktop capability is taken as documented (REQ-T05-13, criterion 5, read on 2026-12-29), so the
          default desktop profile of the base lacks all five.
    """

    ID: ClassVar[str] = "gemini"
    DISPLAY_NAME: ClassVar[str] = "Gemini CLI"
    EXECUTABLE: ClassVar[str] = "gemini"
    CATALOG_PROVIDER: ClassVar[Optional[str]] = "google"
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(AdapterCapability) - {
        AdapterCapability.STRUCTURED_OUTPUT,
        AdapterCapability.REASONING_LEVELS,
        AdapterCapability.TURN_LIMIT,
        AdapterCapability.SKILL_INVOCATION,
        AdapterCapability.RATE_LIMIT_ANSWER,
        AdapterCapability.PLUGIN_BUNDLE,
        AdapterCapability.MCP_CLIENT,
        AdapterCapability.NOTIFY,
        AdapterCapability.SCHEDULED_RUN,
        AdapterCapability.CONVERSATION,
    }
    GLOBAL_ROOT: ClassVar[Optional[str]] = "~/.gemini"
    TOOL_FOLDER: ClassVar[str] = ".gemini"
    INSTRUCTIONS_FILE: ClassVar[str] = "GEMINI.md"
    SETTINGS_FILE: ClassVar[str] = ".gemini/settings.json"
    PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]] = (
        FileKind.INSTRUCTIONS,
        FileKind.AGENT,
        FileKind.SKILL,
        FileKind.COMMAND,
        FileKind.HOOK,
        FileKind.PERMISSIONS,
    )
    GLOBAL_KINDS: ClassVar[Tuple[FileKind, ...]] = (
        FileKind.INSTRUCTIONS,
        FileKind.AGENT,
        FileKind.SKILL,
        FileKind.COMMAND,
    )
    SCOPE_PRECEDENCE: ClassVar[Tuple[AiToolScope, ...]] = (AiToolScope.PROJECT, AiToolScope.GLOBAL)
    TEMPLATES: ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]] = (
        (FileKind.INSTRUCTIONS, "gemini", "gemini-instructions", False),
        (FileKind.PERMISSIONS, "settings", "gemini-settings", True),
        (FileKind.COMMAND, "ticket-plan", "gemini-command-ticket-plan", False),
        (FileKind.COMMAND, "ticket-run", "gemini-command-ticket-run", False),
    )
    TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]] = {AiToolScope.PROJECT: (".gemini",)}
    KEY_MANAGED_PATHS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]] = {AiToolScope.PROJECT: (".gemini/settings.json",)}
    INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]] = ("GEMINI.md", ".gemini/GEMINI.md")
    INSTRUCTION_GLOBS: ClassVar[Tuple[Tuple[str, str], ...]] = ((".gemini/agents", "*.md"),)
    TOOL_NAMES: ClassVar[Dict[AgentTool, Tuple[str, ...]]] = {
        AgentTool.READ: ("read_file", "read_many_files", "list_directory"),
        AgentTool.SEARCH: ("glob", "search_file_content"),
        AgentTool.EDIT: ("replace",),
        AgentTool.WRITE: ("write_file",),
        AgentTool.SHELL: ("run_shell_command",),
    }
    PROMPT_OPTION: ClassVar[str] = "-p"
    MODEL_OPTION: ClassVar[str] = "--model"
    OUTPUT_FORMAT_OPTION: ClassVar[str] = "--output-format"
    OUTPUT_FORMAT: ClassVar[str] = "json"
    ALLOWED_TOOLS_OPTION: ClassVar[str] = "--allowed-tools"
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
            AdapterCapability.STRUCTURED_OUTPUT,
            "The orchestrator reads the JSON envelope of gemini -p --output-format json "
            "and parses the answer text as the result.",
            "Gemini CLI cannot hold its answer to a JSON schema.",
        ),
        (
            AdapterCapability.RATE_LIMIT_ANSWER,
            "A rate-limited run ends as a failed run, and no hold is reported from the tool.",
            "Gemini CLI does not tell a rate-limit answer. "
            "A rate-limited run ends as a failed run, and no hold is reported from the tool.",
        ),
    )

    def __init__(self, executable: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        """Create the adapter.

        Args:
            executable (Optional[str]): The executable to run, looked up on ``PATH`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(executable)
        self.logger = logger if logger else getLogger(__name__)
        self.output_reader = GeminiOutputReader()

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
            SEAdapterKindUnsupported: When Gemini CLI has no file of that kind.
        """
        prefix = f"{self.TOOL_FOLDER}/" if scope.name == AiToolScope.PROJECT else ""
        match kind:
            case FileKind.INSTRUCTIONS:
                path = self.INSTRUCTIONS_FILE
            case FileKind.AGENT:
                path = f"{prefix}agents/{name}.md"
            case FileKind.SKILL:
                path = f"{prefix}skills/{name}/SKILL.md"
            case FileKind.COMMAND:
                path = f"{prefix}commands/{name}.toml"
            case FileKind.HOOK | FileKind.PERMISSIONS:
                path = self.SETTINGS_FILE
            case _:
                raise self._unsupported(kind, scope)
        self.logger.debug("Gemini path of %s %s is %s.", kind.value, name, path)
        return path

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        """Build the command of one headless run.

        Args:
            executable (str): The resolved executable.
            request (AgentRequest): The request.
            model (str): The model of the request's tier.

        Returns:
            HeadlessCommand: The ``gemini -p`` command, with nothing on its standard input.
        """
        arguments = [
            executable,
            self.PROMPT_OPTION,
            request.prompt,
            self.MODEL_OPTION,
            model,
            self.OUTPUT_FORMAT_OPTION,
            self.OUTPUT_FORMAT,
        ]
        names = self._tool_names(request)
        if names:
            arguments.extend([self.ALLOWED_TOOLS_OPTION, ",".join(names)])
        self.logger.debug("Gemini command built with %d allowed tools.", len(names))
        return self._headless(arguments, request, "")

    ############################
    # Publicly Exposed Methods #
    ############################

    def rule_layout(self) -> Optional[RuleLayout]:
        """Give the layout of the rules of the tool.

        Returns:
            Optional[RuleLayout]: A new ``GeminiRuleLayout``.
        """
        return GeminiRuleLayout()

    def instruction_reader(self) -> Optional[InstructionReader]:
        """Give the reader of the instruction files of the tool.

        Returns:
            Optional[InstructionReader]: A new ``GeminiInstructionReader``.
        """
        return GeminiInstructionReader()

    def hook_mapping(self) -> Optional[HookMapping]:
        """Give the mapping between Gemini CLI and the hooks.

        Returns:
            Optional[HookMapping]: A new ``GeminiHookMapping``.
        """
        return GeminiHookMapping()

    def render_agent(self, agent: AgentDefinition) -> str:
        """Render the file of one agent, its tools listed one by one in the front matter.

        Args:
            agent (AgentDefinition): The agent.

        Returns:
            str: The front matter of name, description, model and tools, then the body.

        Raises:
            SEAdapterTierUnknown: When Gemini CLI has no model for the agent's tier.

        Notes:
            - The base class writes the tools as one string, but an agent file of Gemini CLI holds a YAML list.
        """
        front: Dict[str, Union[str, List[str]]] = {
            "name": agent.kind.value,
            "description": agent.description,
            "model": self.model_for_tier(agent.tier),
            "tools": self.agent_tools(agent),
        }
        header = yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=self.FRONT_MATTER_WIDTH_CHARS)
        self.logger.debug("Rendered the %s agent for %s.", agent.kind.value, self.ID)
        return f"---\n{header}---\n\n{self.agent_body(agent)}"

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple, Union

# Third-party imports
import yaml

# First-party imports
from hscaffold.core.instruction.reader import InstructionReader
from hscaffold.extension.adapter.ai.antigravity.instruction.reader import AntigravityInstructionReader
from hscaffold.extension.adapter.ai.antigravity.output.output import AntigravityOutputReader
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.agent.definition.definition import AgentDefinition
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec


class AntigravityAdapter(AiToolAdapter[AntigravityOutputReader]):
    """The adapter of Antigravity CLI, which says what to write and where, and writes nothing itself.

    Attributes:
        ID (ClassVar[str]): ``antigravity``.
        DISPLAY_NAME (ClassVar[str]): ``Antigravity CLI``.
        EXECUTABLE (ClassVar[str]): The executable, ``agy``.
        CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): The capabilities the adapter implements.
        GLOBAL_ROOT (ClassVar[Optional[str]]): The root of the global scope.
        RULES_INDEX_NAME (ClassVar[str]): The name of the rules index file.
        USER_SETTINGS_PATH (ClassVar[str]): The user's settings, never a target: another task merges it key by key.
        PROJECT_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the project scope holds.
        GLOBAL_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the global scope holds.
        VERSION_TIMEOUT_S (ClassVar[int]): The time allowed to read the version, in seconds.
        PROJECT_PREFIX (ClassVar[str]): The folder of the project scope's files.
        INSTRUCTIONS_FILE (ClassVar[str]): The instructions file.
        PROMPT_OPTION (ClassVar[str]): The option that runs one prompt.
        MODEL_OPTION (ClassVar[str]): The option that sets the model.
        FORMAT_OPTIONS (ClassVar[Tuple[str, str]]): The options that ask for the JSON envelope.
        TEMPLATES (ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]]): The kind, name, template id and
            repository-only flag of each file the adapter writes itself. The agents and the skills come from the
            neutral packs.
        TOOL_FOLDERS (ClassVar[Dict[AiToolScope, Tuple[str, ...]]]): ``.agents`` at the project scope.
        KEY_MANAGED_PATHS (ClassVar[Dict[AiToolScope, Tuple[str, ...]]]): ``.agents/mcp_config.json`` at the
            project scope, none at the global scope.
        INSTRUCTION_PATHS (ClassVar[Tuple[str, ...]]): ``AGENTS.md``.
        INSTRUCTION_GLOBS (ClassVar[Tuple[Tuple[str, str], ...]]): The rules, then the agents, of ``.agents``.
        TIER_MODELS (ClassVar[Dict[AgentTier, str]]): The model of each tier.
        TOOL_NAMES (ClassVar[Dict[AgentTool, Tuple[str, ...]]]): The tool names of Antigravity CLI for each tool.
        FORBIDDEN_ACTIONS (ClassVar[Tuple[str, ...]]): The actions an agent never takes.
        LACKS (ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]): The commands, the permissions, the
            structured output, the tool limits and the rate-limit answer.
        CI_LACKS (ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]): The headless mode, which has no
            documented sign-in for CI.
        output_reader (AntigravityOutputReader): The reader of the output of a headless run.
        logger (Logger): Logger instance.

    Notes:
        - ``instruction_reader`` gives the ``AntigravityInstructionReader``, whose ``setting_reader`` reads
          ``.agents/hooks.json``.
        - No folder exception. ``.agents/mcp_config.json`` is merged key by key with the team's keys at the project
          scope, and the user's settings are never a target.
    """

    ID: ClassVar[str] = "antigravity"
    DISPLAY_NAME: ClassVar[str] = "Antigravity CLI"
    EXECUTABLE: ClassVar[str] = "agy"
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(
        {
            AdapterCapability.INSTRUCTIONS,
            AdapterCapability.AGENTS,
            AdapterCapability.SKILLS,
            AdapterCapability.HOOKS,
            AdapterCapability.HEADLESS,
            AdapterCapability.TIERS,
        }
    )
    GLOBAL_ROOT: ClassVar[Optional[str]] = "~/.gemini/config"
    RULES_INDEX_NAME: ClassVar[str] = "rules"
    USER_SETTINGS_PATH: ClassVar[str] = "~/.gemini/antigravity-cli/settings.json"
    PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]] = (
        FileKind.INSTRUCTIONS,
        FileKind.RULE,
        FileKind.AGENT,
        FileKind.SKILL,
        FileKind.HOOK,
        FileKind.SKELETON,
    )
    GLOBAL_KINDS: ClassVar[Tuple[FileKind, ...]] = (FileKind.INSTRUCTIONS, FileKind.AGENT, FileKind.SKILL)
    VERSION_TIMEOUT_S: ClassVar[int] = 10
    PROJECT_PREFIX: ClassVar[str] = ".agents/"
    INSTRUCTIONS_FILE: ClassVar[str] = "AGENTS.md"
    PROMPT_OPTION: ClassVar[str] = "-p"
    MODEL_OPTION: ClassVar[str] = "--model"
    FORMAT_OPTIONS: ClassVar[Tuple[str, str]] = ("--output-format", "json")
    TEMPLATES: ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]] = (
        (FileKind.INSTRUCTIONS, "agents", "antigravity-instructions", False),
        (FileKind.RULE, "hscaffold", "antigravity-rule-hscaffold", True),
        (FileKind.RULE, "rules", "antigravity-rules-index", True),
        (FileKind.HOOK, "hooks", "antigravity-hooks", True),
        (FileKind.SKELETON, "mcp-config", "antigravity-mcp-config", True),
    )
    TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]] = {AiToolScope.PROJECT: (".agents",)}
    KEY_MANAGED_PATHS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]] = {
        AiToolScope.PROJECT: (".agents/mcp_config.json",)
    }
    INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]] = ("AGENTS.md",)
    INSTRUCTION_GLOBS: ClassVar[Tuple[Tuple[str, str], ...]] = ((".agents/rules", "*.md"), (".agents/agents", "*.md"))
    TIER_MODELS: ClassVar[Dict[AgentTier, str]] = {
        AgentTier.STRONG: "gemini-2.5-pro",
        AgentTier.MID: "gemini-2.5-flash",
        AgentTier.LIGHT: "gemini-2.5-flash-lite",
    }
    TOOL_NAMES: ClassVar[Dict[AgentTool, Tuple[str, ...]]] = {
        AgentTool.READ: ("read_file", "read_many_files", "list_directory"),
        AgentTool.SEARCH: ("glob", "search_file_content"),
        AgentTool.EDIT: ("replace",),
        AgentTool.WRITE: ("write_file",),
        AgentTool.SHELL: ("run_shell_command",),
    }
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
            AdapterCapability.COMMANDS,
            "The harness's commands are installed as skills in .agents/skills/.",
            "Antigravity CLI has no commands folder.",
        ),
        (
            AdapterCapability.PERMISSIONS,
            "The guards are written in .agents/hooks.json as hooks that refuse through their JSON "
            "answer, and the Git hooks refuse the pushes to long-lived branches.",
            "Antigravity CLI reads its permissions only from the user's own settings, "
            "with no project permissions file.",
        ),
        (
            AdapterCapability.STRUCTURED_OUTPUT,
            "The orchestrator reads the JSON envelope of agy -p --output-format json "
            "and parses the answer text as the result.",
            "Antigravity CLI cannot hold its answer to a JSON schema.",
        ),
        (
            AdapterCapability.TOOL_LIMITS,
            "Each agent of .agents/agents/ lists its tools, and the orchestrator's checks "
            "at hand-back catch a change an agent was not allowed to make.",
            "The agy -p command takes no documented tool list for one run.",
        ),
        (
            AdapterCapability.RATE_LIMIT_ANSWER,
            "A rate-limited run ends as a failed run, and no hold is reported from the tool.",
            "Antigravity CLI does not tell a rate-limit answer. A rate-limited run ends as a failed run, "
            "and no hold is reported from the tool.",
        ),
    )
    CI_LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]] = (
        (
            AdapterCapability.HEADLESS,
            "No agent of Antigravity CLI is started in CI, and the pipeline runs its checks without it.",
            "Antigravity CLI has no documented sign-in for CI.",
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
        self.output_reader = AntigravityOutputReader()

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
            str: The relative path, with ``/`` only.
        """
        prefix = self.PROJECT_PREFIX if scope.name == AiToolScope.PROJECT else ""
        match kind:
            case FileKind.INSTRUCTIONS:
                path = self.INSTRUCTIONS_FILE
            case FileKind.RULE if name == self.RULES_INDEX_NAME:
                path = f"{self.PROJECT_PREFIX}rules.json"
            case FileKind.RULE:
                path = f"{self.PROJECT_PREFIX}rules/{name}.md"
            case FileKind.AGENT:
                path = f"{prefix}agents/{name}.md"
            case FileKind.SKILL:
                path = f"{prefix}skills/{name}/SKILL.md"
            case FileKind.HOOK:
                path = f"{self.PROJECT_PREFIX}hooks.json"
            case _:
                path = f"{self.PROJECT_PREFIX}mcp_config.json"
        self.logger.debug("Antigravity path of %s %s is %s.", kind.value, name, path)
        return path

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        """Build the command of one headless run, with no tool option.

        Args:
            executable (str): The resolved executable.
            request (AgentRequest): The request to run.
            model (str): The model of the request's tier.

        Returns:
            HeadlessCommand: The command, run in the request's worktree.
        """
        self.logger.debug("Antigravity command built for model %s.", model)
        arguments = [executable, self.PROMPT_OPTION, request.prompt, self.MODEL_OPTION, model, *self.FORMAT_OPTIONS]
        return self._headless(arguments, request, "")

    ############################
    # Publicly Exposed Methods #
    ############################

    def instruction_reader(self) -> Optional[InstructionReader]:
        """Give the reader of the instruction files of the tool.

        Returns:
            Optional[InstructionReader]: A new ``AntigravityInstructionReader``.
        """
        return AntigravityInstructionReader()

    def render_agent(self, agent: AgentDefinition) -> str:
        """Render the file of one agent, its tools listed one by one in the front matter.

        Args:
            agent (AgentDefinition): The agent.

        Returns:
            str: The front matter of name, description, model and tools, then the body.

        Raises:
            SEAdapterTierUnknown: When Antigravity CLI has no model for the agent's tier.

        Notes:
            - The base class writes no tool list for a tool without tool limits, but an agent file of
              Antigravity CLI does hold one.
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

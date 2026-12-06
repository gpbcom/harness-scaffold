from __future__ import annotations

# Standard library imports
from logging import Logger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple

# First-party imports
from hscaffold.adapters.ai.ai_tool_adapter import AiToolAdapter
from hscaffold.adapters.ai.antigravity.outputs.output_reader import AntigravityOutputReader
from hscaffold.models.agent_runs.enums import AgentTier, AgentTool
from hscaffold.models.agent_runs.outputs.output import AgentOutput
from hscaffold.models.agent_runs.requests.request import AgentRequest
from hscaffold.models.ai_adapters.enums import AdapterCapability, FileKind
from hscaffold.models.ai_adapters.file_specs.file_spec import FileSpec
from hscaffold.models.ai_adapters.headless_commands.headless_command import HeadlessCommand
from hscaffold.models.ai_adapters.lacks.lack import Lack
from hscaffold.models.ai_adapters.scope_specs.scope_spec import ScopeSpec
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.config.harness_config.harness_config import HarnessConfig


class AntigravityAdapter(AiToolAdapter):
    """The adapter of Antigravity CLI, which says what to write and where, and writes nothing itself.

    Attributes:
        ID (ClassVar[str]): ``antigravity``.
        DISPLAY_NAME (ClassVar[str]): ``Antigravity CLI``.
        EXECUTABLE (ClassVar[str]): The executable, ``agy``.
        CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): The capabilities the adapter implements.
        PROJECT_ROOT (ClassVar[str]): The root of the project scope.
        GLOBAL_ROOT (ClassVar[str]): The root of the global scope.
        RULES_INDEX_NAME (ClassVar[str]): The name of the rules index file.
        USER_SETTINGS_PATH (ClassVar[str]): The user's settings, never a target: another task merges it key by key.
        TEMPLATES_FOLDER (ClassVar[str]): The folder of the template files, beside this module.
        PROJECT_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the project scope holds.
        GLOBAL_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the global scope holds.
        TEMPLATE_VERSION (ClassVar[str]): The version of every template.
        VERSION_TIMEOUT_S (ClassVar[int]): The time allowed to read the version, in seconds.
        PROJECT_PREFIX (ClassVar[str]): The folder of the project scope's files.
        INSTRUCTIONS_FILE (ClassVar[str]): The instructions file.
        PROMPT_OPTION (ClassVar[str]): The option that runs one prompt.
        MODEL_OPTION (ClassVar[str]): The option that sets the model.
        FORMAT_OPTIONS (ClassVar[Tuple[str, str]]): The options that ask for the JSON envelope.
        TEMPLATES (ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]]): The kind, name, template id and
            repository-only flag of each file.
        TIER_MODELS (ClassVar[Dict[AgentTier, str]]): The model of each tier.
        TOOL_NAMES (ClassVar[Dict[AgentTool, Tuple[str, ...]]]): The tool names of Antigravity CLI for each tool.
        FORBIDDEN_ACTIONS (ClassVar[Tuple[str, ...]]): The actions an agent never takes.
        output_reader (AntigravityOutputReader): The reader of the output of a headless run.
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
    PROJECT_ROOT: ClassVar[str] = "."
    GLOBAL_ROOT: ClassVar[str] = "~/.gemini/config"
    RULES_INDEX_NAME: ClassVar[str] = "rules"
    USER_SETTINGS_PATH: ClassVar[str] = "~/.gemini/antigravity-cli/settings.json"
    TEMPLATES_FOLDER: ClassVar[str] = "templates"
    PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]] = (
        FileKind.INSTRUCTIONS,
        FileKind.RULE,
        FileKind.AGENT,
        FileKind.SKILL,
        FileKind.HOOK,
        FileKind.SKELETON,
    )
    GLOBAL_KINDS: ClassVar[Tuple[FileKind, ...]] = (FileKind.INSTRUCTIONS, FileKind.AGENT, FileKind.SKILL)
    TEMPLATE_VERSION: ClassVar[str] = "1"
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
        (FileKind.AGENT, "planner", "antigravity-agent-planner", False),
        (FileKind.AGENT, "implementer", "antigravity-agent-implementer", False),
        (FileKind.SKILL, "hscaffold", "antigravity-skill-hscaffold", False),
        (FileKind.SKILL, "ticket-plan", "antigravity-skill-ticket-plan", False),
        (FileKind.SKILL, "ticket-run", "antigravity-skill-ticket-run", False),
        (FileKind.HOOK, "hooks", "antigravity-hooks", True),
        (FileKind.SKELETON, "mcp-config", "antigravity-mcp-config", True),
    )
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

    def __init__(self, executable: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        """Create the adapter.

        Args:
            executable (Optional[str]): The executable to run, looked up on ``PATH`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(executable, logger)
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

    def _files(self, config: HarnessConfig, scope: ScopeSpec) -> List[FileSpec]:
        """List the files of one scope.

        Args:
            config (HarnessConfig): The configuration of the harness, which is not read.
            scope (ScopeSpec): The scope to list for.

        Returns:
            List[FileSpec]: The files of the kinds the scope holds, in the order of ``TEMPLATES``.
        """
        specs = [
            FileSpec(
                kind=kind,
                path=self._target_path(kind, name, scope),
                template=template,
                template_version=self.TEMPLATE_VERSION,
                repository_only=repository_only,
            )
            for kind, name, template, repository_only in self.TEMPLATES
            if kind in scope.kinds
        ]
        self.logger.debug("Antigravity lists %d files at %s.", len(specs), scope.name.value)
        return specs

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
        return HeadlessCommand(
            arguments=[executable, self.PROMPT_OPTION, request.prompt, self.MODEL_OPTION, model, *self.FORMAT_OPTIONS],
            environment={},
            working_folder=request.worktree,
            stdin_text="",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def scopes(self) -> List[ScopeSpec]:
        """Declare the project and the global scopes.

        Returns:
            List[ScopeSpec]: The project scope, then the global scope.
        """
        return [
            ScopeSpec(name=AiToolScope.PROJECT, root=self.PROJECT_ROOT, kinds=list(self.PROJECT_KINDS)),
            ScopeSpec(name=AiToolScope.GLOBAL, root=self.GLOBAL_ROOT, kinds=list(self.GLOBAL_KINDS)),
        ]

    def tool_folders(self, scope: AiToolScope) -> List[str]:
        """List the folders Antigravity CLI owns entirely.

        Args:
            scope (AiToolScope): The scope asked for.

        Returns:
            List[str]: ``.agents`` at project scope, none at global scope.

        Raises:
            SEAdapterScopeUnsupported: When the adapter does not declare the scope.
        """
        self.scope(scope)
        self.logger.debug("Antigravity tool folders at %s.", scope.value)
        match scope:
            case AiToolScope.PROJECT:
                return [".agents"]
            case _:
                return []

    def folder_exceptions(self, scope: AiToolScope) -> List[str]:
        """List the paths of the tool folders the engine never writes.

        Args:
            scope (AiToolScope): The scope asked for.

        Returns:
            List[str]: None, at either scope.

        Raises:
            SEAdapterScopeUnsupported: When the adapter does not declare the scope.
        """
        self.scope(scope)
        self.logger.debug("Antigravity folder exceptions at %s.", scope.value)
        return []

    def key_managed_paths(self, scope: AiToolScope) -> List[str]:
        """List the files the engine manages key by key.

        Args:
            scope (AiToolScope): The scope asked for.

        Returns:
            List[str]: None, as the user's settings are never a target.

        Raises:
            SEAdapterScopeUnsupported: When the adapter does not declare the scope.
        """
        self.scope(scope)
        self.logger.debug("Antigravity key-managed paths at %s.", scope.value)
        return []

    def instruction_files(self, root: Path) -> List[Path]:
        """List the instruction and agent files already present, read-only.

        Args:
            root (Path): The root to look in.

        Returns:
            List[Path]: ``AGENTS.md``, then the rules, then the agents, each folder sorted by name.
        """
        found: List[Path] = []
        file = root / self.INSTRUCTIONS_FILE
        if file.is_file():
            found.append(file)
        for folder in (root / ".agents" / "rules", root / ".agents" / "agents"):
            if folder.is_dir():
                found.extend(sorted((item for item in folder.glob("*.md") if item.is_file()), key=lambda p: p.name))
        self.logger.debug("Found %d instruction files.", len(found))
        return found

    def lacks(self) -> List[Lack]:
        """List what Antigravity CLI lacks and what replaces it.

        Returns:
            List[Lack]: The commands, the permissions, the structured output and the tool limits.
        """
        return [
            Lack(
                capability=AdapterCapability.COMMANDS,
                replacement="The harness's commands are installed as skills in .agents/skills/.",
                message="Antigravity CLI has no commands folder.",
            ),
            Lack(
                capability=AdapterCapability.PERMISSIONS,
                replacement="The guards are written in .agents/hooks.json as hooks that refuse through their JSON "
                "answer, and the Git hooks refuse the pushes to long-lived branches.",
                message="Antigravity CLI reads its permissions only from the user's own settings, "
                "with no project permissions file.",
            ),
            Lack(
                capability=AdapterCapability.STRUCTURED_OUTPUT,
                replacement="The orchestrator reads the JSON envelope of agy -p --output-format json "
                "and parses the answer text as the result.",
                message="Antigravity CLI cannot hold its answer to a JSON schema.",
            ),
            Lack(
                capability=AdapterCapability.TOOL_LIMITS,
                replacement="Each agent of .agents/agents/ lists its tools, and the orchestrator's checks "
                "at hand-back catch a change an agent was not allowed to make.",
                message="The agy -p command takes no documented tool list for one run.",
            ),
        ]

    def ci_lacks(self) -> List[Lack]:
        """List what Antigravity CLI lacks in CI, apart from ``lacks``.

        Returns:
            List[Lack]: The headless mode, which has no documented sign-in for CI.
        """
        return [
            Lack(
                capability=AdapterCapability.HEADLESS,
                replacement="No agent of Antigravity CLI is started in CI, "
                "and the pipeline runs its checks without it.",
                message="Antigravity CLI has no documented sign-in for CI.",
            )
        ]

    def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        """Read the output of a headless run.

        Args:
            stdout (str): The standard output.
            stderr (str): The standard error, never logged.
            exit_code (int): The exit code.

        Returns:
            AgentOutput: The text, the structured result and the tokens.
        """
        return self.output_reader.read(stdout, stderr, exit_code)

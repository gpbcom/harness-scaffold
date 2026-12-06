from __future__ import annotations

# Standard library imports
import json
from logging import Logger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.adapters.ai.ai_tool_adapter import AiToolAdapter
from hscaffold.models.agent_runs.enums import AgentTier, AgentTool
from hscaffold.models.agent_runs.outputs.exceptions import SEInvalidAgentOutputException
from hscaffold.models.agent_runs.outputs.output import AgentOutput
from hscaffold.models.agent_runs.requests.request import AgentRequest
from hscaffold.models.ai_adapters.enums import AdapterCapability, FileKind
from hscaffold.models.ai_adapters.exceptions import SEAdapterOutputUnreadable
from hscaffold.models.ai_adapters.file_specs.file_spec import FileSpec
from hscaffold.models.ai_adapters.headless_commands.headless_command import HeadlessCommand
from hscaffold.models.ai_adapters.lacks.lack import Lack
from hscaffold.models.ai_adapters.scope_specs.scope_spec import ScopeSpec
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.managed.templates.template import Template


class ClaudeCodeAdapter(AiToolAdapter):
    """The adapter of Claude Code, which says what to write and where, and writes nothing itself.

    Attributes:
        ID (ClassVar[str]): ``claude-code``.
        DISPLAY_NAME (ClassVar[str]): ``Claude Code``.
        EXECUTABLE (ClassVar[str]): ``claude``.
        CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): Every capability.
        TEMPLATE_PREFIX (ClassVar[str]): The prefix of the template ids.
        TEMPLATE_VERSION (ClassVar[str]): The version of every template.
        PROJECT_ROOT (ClassVar[str]): The root of the project scope.
        GLOBAL_ROOT (ClassVar[str]): The root of the global scope.
        GLOBAL_FOLDER (ClassVar[str]): The folder of the global scope below the home folder.
        INSTRUCTIONS_FILE (ClassVar[str]): The instructions file.
        SETTINGS_PATH (ClassVar[str]): The settings file, at the project scope.
        CI_SETTINGS_PATH (ClassVar[str]): The settings file of the agents in CI.
        MCP_PATH (ClassVar[str]): The file of the MCP servers.
        LOCAL_SETTINGS_PATH (ClassVar[str]): The personal settings file, never written.
        WORKTREES_FOLDER (ClassVar[str]): The folder of the worktrees, never written.
        READ_ONLY_ALLOW (ClassVar[Tuple[str, ...]]): The only allow entries of the harness.
        WIDE_ALLOW_PATTERNS (ClassVar[Tuple[str, ...]]): The allow entries refused as wider than the read-only list.
        CI_DENY (ClassVar[Tuple[str, ...]]): The commands no agent in CI may run, as in the CI template.
        GUARD_ROLE_HOOK (ClassVar[str]): The name of the hook of the agents in CI.
        RULE_INDEX_NAME (ClassVar[str]): The name of the rule index.
        PROJECT_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the project scope holds.
        GLOBAL_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the global scope holds.
        AGENT_NAMES (ClassVar[Tuple[str, ...]]): The names of the agents.
        SKILL_NAMES (ClassVar[Tuple[str, ...]]): The names of the skills.
        HOOK_EVENTS (ClassVar[Dict[str, str]]): The Claude Code event of each hook.
        HOOK_COMMAND_PREFIX (ClassVar[str]): The start of every hook command.
        TIER_MODELS (ClassVar[Dict[AgentTier, str]]): The model of each tier.
        TOOL_NAMES (ClassVar[Dict[AgentTool, Tuple[str, ...]]]): The tool names of each generic tool.
        OUTPUT_FORMAT (ClassVar[str]): The output format of a headless run.
        FORBIDDEN_ACTIONS (ClassVar[Tuple[str, ...]]): The actions an agent never takes.
    """

    ID: ClassVar[str] = "claude-code"
    DISPLAY_NAME: ClassVar[str] = "Claude Code"
    EXECUTABLE: ClassVar[str] = "claude"
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(AdapterCapability)
    TEMPLATE_PREFIX: ClassVar[str] = "claude-code"
    TEMPLATE_VERSION: ClassVar[str] = "1"
    PROJECT_ROOT: ClassVar[str] = "."
    GLOBAL_ROOT: ClassVar[str] = "~/.claude"
    GLOBAL_FOLDER: ClassVar[str] = ".claude"
    INSTRUCTIONS_FILE: ClassVar[str] = "CLAUDE.md"
    SETTINGS_PATH: ClassVar[str] = ".claude/settings.json"
    CI_SETTINGS_PATH: ClassVar[str] = ".claude/ci/settings.json"
    MCP_PATH: ClassVar[str] = ".mcp.json"
    LOCAL_SETTINGS_PATH: ClassVar[str] = ".claude/settings.local.json"
    WORKTREES_FOLDER: ClassVar[str] = ".claude/worktrees/"
    READ_ONLY_ALLOW: ClassVar[Tuple[str, ...]] = ("Bash(hscaffold doctor)",)
    WIDE_ALLOW_PATTERNS: ClassVar[Tuple[str, ...]] = (
        "Bash",
        "Bash(*)",
        "Bash(git commit",
        "Bash(git merge",
        "Bash(git rebase",
        "Bash(git stash",
        "Bash(git reset",
        "Bash(git push",
        "Bash(gh pr merge",
        "Bash(git:",
        "Bash(gh:",
    )
    CI_DENY: ClassVar[Tuple[str, ...]] = (
        "Bash(gh pr merge:*)",
        "Bash(gh pr ready:*)",
        "Bash(gh project item-edit:*)",
        "Bash(gh label delete:*)",
        "Bash(gh workflow run:*)",
        "Bash(gh release create:*)",
        "Bash(kubectl apply:*)",
        "Bash(kubectl delete:*)",
        "Bash(helm upgrade:*)",
        "Bash(helm uninstall:*)",
        "Bash(terraform apply:*)",
        "Bash(terraform destroy:*)",
    )
    GUARD_ROLE_HOOK: ClassVar[str] = "guard-role"
    RULE_INDEX_NAME: ClassVar[str] = "index"
    PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]] = (
        FileKind.INSTRUCTIONS,
        FileKind.AGENT,
        FileKind.SKILL,
        FileKind.COMMAND,
        FileKind.HOOK,
        FileKind.PERMISSIONS,
        FileKind.RULE,
        FileKind.CI,
    )
    GLOBAL_KINDS: ClassVar[Tuple[FileKind, ...]] = (
        FileKind.INSTRUCTIONS,
        FileKind.AGENT,
        FileKind.SKILL,
        FileKind.COMMAND,
    )
    AGENT_NAMES: ClassVar[Tuple[str, ...]] = (
        "planner",
        "reviewer",
        "efficiency-analyst",
        "implementer",
        "test-writer",
        "frontend-implementer",
        "integrator",
        "ticket-writer",
        "explainer",
        "doc-writer",
        "scribe",
        "verifier",
        "runner",
    )
    SKILL_NAMES: ClassVar[Tuple[str, ...]] = ("board", "interview", "release")
    HOOK_EVENTS: ClassVar[Dict[str, str]] = {
        "guard-git": "PreToolUse",
        "guard-ownership": "PreToolUse",
        "format-edited": "PostToolUse",
        "check-touched": "SubagentStop",
        "sync-branches": "SessionStart",
    }
    HOOK_COMMAND_PREFIX: ClassVar[str] = "hscaffold hook "
    TIER_MODELS: ClassVar[Dict[AgentTier, str]] = {
        AgentTier.STRONG: "opus",
        AgentTier.MID: "sonnet",
        AgentTier.LIGHT: "haiku",
    }
    TOOL_NAMES: ClassVar[Dict[AgentTool, Tuple[str, ...]]] = {
        AgentTool.READ: ("Read",),
        AgentTool.SEARCH: ("Grep", "Glob"),
        AgentTool.EDIT: ("Edit",),
        AgentTool.WRITE: ("Write",),
        AgentTool.SHELL: ("Bash",),
    }
    OUTPUT_FORMAT: ClassVar[str] = "json"
    FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]] = (
        "git-commit",
        "git-merge",
        "git-rebase",
        "git-stash",
        "git-reset",
        "git-push",
        "write-plan-approval",
        "write-push-approval",
        "remove-approval-label",
        "start-release",
        "set-bypass-variable",
    )

    def __init__(self, executable: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        """Create the adapter.

        Args:
            executable (Optional[str]): The executable to run, looked up on ``PATH`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(executable, logger)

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
        """
        prefix = "" if scope.name == AiToolScope.GLOBAL else ".claude/"
        match kind:
            case FileKind.AGENT:
                path = f"{prefix}agents/{name}.md"
            case FileKind.SKILL:
                path = f"{prefix}skills/{name}/SKILL.md"
            case FileKind.COMMAND:
                path = f"{prefix}commands/{name}.md"
            case FileKind.HOOK | FileKind.PERMISSIONS:
                path = self.SETTINGS_PATH
            case FileKind.RULE:
                path = f".claude/rules/{name}.md"
            case FileKind.CI:
                path = self.CI_SETTINGS_PATH
            case _:
                path = self.INSTRUCTIONS_FILE
        self.logger.debug("Claude Code path of %s %s is %s.", kind.value, name, path)
        return path

    def _files(self, config: HarnessConfig, scope: ScopeSpec) -> List[FileSpec]:
        """List the files of one scope.

        Args:
            config (HarnessConfig): The configuration of the harness.
            scope (ScopeSpec): The scope to list for.

        Returns:
            List[FileSpec]: The files, in the order of the specification.
        """
        project = scope.name == AiToolScope.PROJECT
        specs: List[FileSpec] = []
        if project:
            specs.append(self._spec(FileKind.INSTRUCTIONS, self.INSTRUCTIONS_FILE, "instructions", True))
        for name in self.AGENT_NAMES:
            specs.append(self._spec(FileKind.AGENT, self._target_path(FileKind.AGENT, name, scope), f"agents/{name}"))
        for name in self.SKILL_NAMES:
            specs.append(self._spec(FileKind.SKILL, self._target_path(FileKind.SKILL, name, scope), f"skills/{name}"))
        if project:
            specs.append(self._spec(FileKind.PERMISSIONS, self.SETTINGS_PATH, "settings", True))
            rule_path = self._target_path(FileKind.RULE, self.RULE_INDEX_NAME, scope)
            specs.append(self._spec(FileKind.RULE, rule_path, "rules/index", True))
            specs.append(self._spec(FileKind.CI, self.CI_SETTINGS_PATH, "ci-settings", True))
            specs.append(self._spec(FileKind.PERMISSIONS, self.MCP_PATH, "mcp", True))
        self.logger.debug("Claude Code lists %d files at %s.", len(specs), scope.name.value)
        return specs

    def _spec(self, kind: FileKind, path: str, template: str, repository_only: bool = False) -> FileSpec:
        """Build one file spec.

        Args:
            kind (FileKind): The kind of file.
            path (str): The path of the file.
            template (str): The template id, without its prefix.
            repository_only (bool): Whether the file belongs to one repository.

        Returns:
            FileSpec: The spec.
        """
        return FileSpec(
            kind=kind,
            path=path,
            template=f"{self.TEMPLATE_PREFIX}/{template}",
            template_version=self.TEMPLATE_VERSION,
            repository_only=repository_only,
        )

    def _hook_commands(self, settings: Dict[str, JsonValue]) -> List[str]:
        """List every hook command of a settings object.

        Args:
            settings (Dict[str, JsonValue]): The settings read.

        Returns:
            List[str]: The commands.
        """
        commands: List[str] = []
        hooks = settings.get("hooks")
        for entries in hooks.values() if isinstance(hooks, dict) else []:
            for entry in entries if isinstance(entries, list) else []:
                inner = entry.get("hooks") if isinstance(entry, dict) else None
                for hook in inner if isinstance(inner, list) else []:
                    command = hook.get("command") if isinstance(hook, dict) else None
                    if isinstance(command, str):
                        commands.append(command)
        self.logger.debug("Found %d hook commands.", len(commands))
        return commands

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        """Build the command of one headless run.

        Args:
            executable (str): The resolved executable.
            request (AgentRequest): The request.
            model (str): The model of the request's tier.

        Returns:
            HeadlessCommand: The command, with the prompt on its standard input.
        """
        arguments = [executable, "-p", "--model", model, "--output-format", self.OUTPUT_FORMAT]
        names: List[str] = []
        for tool in request.tools:
            for name in self.TOOL_NAMES[tool]:
                if name not in names:
                    names.append(name)
        if names:
            arguments.extend(["--allowedTools", ",".join(names)])
        self.logger.debug("Claude Code command built with %d tool names.", len(names))
        return HeadlessCommand(
            arguments=arguments,
            environment={},
            working_folder=request.worktree,
            stdin_text=request.prompt,
        )

    def _unreadable(self, cause: str) -> SEAdapterOutputUnreadable:
        """Build the error of an unreadable output.

        Args:
            cause (str): What is wrong, without any content of the output.

        Returns:
            SEAdapterOutputUnreadable: The error to raise.
        """
        return SEAdapterOutputUnreadable(self.ID, cause, "Run the agent again.")

    def _tokens(self, data: Dict[str, JsonValue]) -> Optional[Dict[str, int]]:
        """Read the tokens used per model.

        Args:
            data (Dict[str, JsonValue]): The output object.

        Returns:
            Optional[Dict[str, int]]: The tokens per model, or None when absent or malformed.
        """
        usage = data.get("modelUsage")
        if not isinstance(usage, dict):
            self.logger.debug("The output holds no model usage.")
            return None
        tokens: Dict[str, int] = {}
        for model, entry in usage.items():
            if not isinstance(entry, dict):
                self.logger.warning("The model usage of the output is malformed.")
                return None
            used = entry.get("inputTokens")
            produced = entry.get("outputTokens")
            if isinstance(used, bool) or not isinstance(used, int):
                return None
            if isinstance(produced, bool) or not isinstance(produced, int):
                return None
            tokens[model] = used + produced
        return tokens

    def _structured(self, data: Dict[str, JsonValue], text: str) -> Optional[Dict[str, JsonValue]]:
        """Read the structured result.

        Args:
            data (Dict[str, JsonValue]): The output object.
            text (str): The ``result`` text.

        Returns:
            Optional[Dict[str, JsonValue]]: The structured result, or None.
        """
        structured = data.get("structured_output")
        if isinstance(structured, dict):
            self.logger.debug("The output holds a structured result.")
            return structured
        try:
            parsed = json.loads(text)
        except ValueError:
            return None
        return parsed if isinstance(parsed, dict) else None

    ############################
    # Publicly Exposed Methods #
    ############################

    def scopes(self) -> List[ScopeSpec]:
        """Declare the project and global scopes.

        Returns:
            List[ScopeSpec]: The two scopes.
        """
        return [
            ScopeSpec(name=AiToolScope.PROJECT, root=self.PROJECT_ROOT, kinds=list(self.PROJECT_KINDS)),
            ScopeSpec(name=AiToolScope.GLOBAL, root=self.GLOBAL_ROOT, kinds=list(self.GLOBAL_KINDS)),
        ]

    def templates(self) -> List[Template]:
        """List the templates of the adapter, sorted by id.

        Returns:
            List[Template]: One template per file of the templates folder.
        """
        folder = Path(__file__).parent / "templates"
        paths: Dict[str, str] = {
            "instructions": "instructions.md",
            "settings": "settings.json",
            "rules/index": "rules/index.md",
            "ci-settings": "ci/settings.json",
            "mcp": "mcp.json",
        }
        for name in self.AGENT_NAMES:
            paths[f"agents/{name}"] = f"agents/{name}.md"
        for name in self.SKILL_NAMES:
            paths[f"skills/{name}"] = f"skills/{name}.md"
        found = [
            Template(id=f"{self.TEMPLATE_PREFIX}/{key}", version=self.TEMPLATE_VERSION, path=folder / value)
            for key, value in paths.items()
        ]
        found.sort(key=lambda template: template.id)
        self.logger.debug("Claude Code holds %d templates.", len(found))
        return found

    def tool_folders(self, scope: AiToolScope) -> List[str]:
        """List the folders the tool owns at one scope.

        Args:
            scope (AiToolScope): The scope.

        Returns:
            List[str]: ``.claude`` at the project scope, nothing at the global one.
        """
        match self.scope(scope).name:
            case AiToolScope.PROJECT:
                return [self.GLOBAL_FOLDER]
            case _:
                return []

    def folder_exceptions(self, scope: AiToolScope) -> List[str]:
        """List the paths of the tool folder the engine never manages.

        Args:
            scope (AiToolScope): The scope.

        Returns:
            List[str]: The personal settings and the worktrees at the project scope, nothing at the global one.
        """
        match self.scope(scope).name:
            case AiToolScope.PROJECT:
                return [self.LOCAL_SETTINGS_PATH, self.WORKTREES_FOLDER]
            case _:
                return []

    def key_managed_paths(self, scope: AiToolScope) -> List[str]:
        """List the files the engine manages key by key.

        Args:
            scope (AiToolScope): The scope.

        Returns:
            List[str]: The settings and MCP files at the project scope, nothing at the global one.
        """
        match self.scope(scope).name:
            case AiToolScope.PROJECT:
                return [self.SETTINGS_PATH, self.MCP_PATH]
            case _:
                return []

    def settings_problems(self, settings: Dict[str, JsonValue]) -> List[str]:
        """Check a settings object, without opening any file.

        Args:
            settings (Dict[str, JsonValue]): The settings read.

        Returns:
            List[str]: The problems, sorted.
        """
        problems: List[str] = []
        permissions = settings.get("permissions")
        allow = permissions.get("allow") if isinstance(permissions, dict) else None
        for entry in allow if isinstance(allow, list) else []:
            if not isinstance(entry, str):
                continue
            if any(
                entry == pattern or (pattern != "Bash" and entry.startswith(pattern))
                for pattern in self.WIDE_ALLOW_PATTERNS
            ):
                problems.append(f"allow entry wider than the read-only list: {entry}")
        known = set(self.HOOK_EVENTS) | {self.GUARD_ROLE_HOOK}
        prefix = self.HOOK_COMMAND_PREFIX
        for command in self._hook_commands(settings):
            if command.startswith(prefix) and command[len(prefix) :] not in known:
                problems.append(f"hook command not in the catalogue: {command}")
        self.logger.debug("Claude Code settings hold %d problems.", len(problems))
        return sorted(problems)

    def instruction_files(self, root: Path) -> List[Path]:
        """List the instruction files already present, read-only.

        Args:
            root (Path): The root to look in.

        Returns:
            List[Path]: The existing ones of ``CLAUDE.md`` and ``.claude``.
        """
        present = [path for path in (root / self.INSTRUCTIONS_FILE, root / self.GLOBAL_FOLDER) if path.exists()]
        self.logger.debug("Found %d instruction files.", len(present))
        return present

    def lacks(self) -> List[Lack]:
        """List what the tool lacks.

        Returns:
            List[Lack]: Nothing.
        """
        return []

    def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        """Read the output of ``claude -p --output-format json``.

        Args:
            stdout (str): The standard output.
            stderr (str): The standard error, never logged.
            exit_code (int): The exit code.

        Returns:
            AgentOutput: The text, the structured result and the tokens.

        Raises:
            SEAdapterOutputUnreadable: When the output is not a usable result.
        """
        try:
            data = json.loads(stdout)
        except ValueError as error:
            self.logger.error("The %s output is unreadable.", self.DISPLAY_NAME)
            raise self._unreadable("The output is not JSON.") from error
        if not isinstance(data, dict):
            self.logger.error("The %s output is unreadable.", self.DISPLAY_NAME)
            raise self._unreadable("The output is not a JSON object.")
        text = data.get("result")
        if not isinstance(text, str):
            self.logger.error("The %s output is unreadable.", self.DISPLAY_NAME)
            raise self._unreadable("The output has no text result.")
        if data.get("is_error") is True:
            self.logger.error("The %s output is unreadable.", self.DISPLAY_NAME)
            raise self._unreadable("The tool reported an error.")
        if exit_code != 0:
            self.logger.warning("%s exited with code %d and a readable result.", self.DISPLAY_NAME, exit_code)
        try:
            output = AgentOutput(text=text, result=self._structured(data, text), tokens=self._tokens(data))
        except SEInvalidAgentOutputException as error:
            self.logger.error("The %s output is unreadable.", self.DISPLAY_NAME)
            raise self._unreadable("The output does not fit an agent output.") from error
        self.logger.info("Read the output of %s.", self.DISPLAY_NAME)
        return output

    def scope_folder(self, scope: AiToolScope, project_root: Path, home_root: Path) -> Path:
        """Give the folder a scope is written in.

        Args:
            scope (AiToolScope): The scope.
            project_root (Path): The project root.
            home_root (Path): The home folder.

        Returns:
            Path: The project root, or the global folder below the home folder.
        """
        self.scope(scope)
        self.logger.debug("Folder of the %s scope asked.", scope.value)
        if scope == AiToolScope.PROJECT:
            return project_root
        return home_root / self.GLOBAL_FOLDER

    def file_in_force(self, kind: FileKind, name: str, project_root: Path, home_root: Path) -> Optional[Path]:
        """Find the file in force: the project file wins over the global one (BR-F3-04).

        Args:
            kind (FileKind): The kind of file.
            name (str): The name of the file.
            project_root (Path): The project root.
            home_root (Path): The home folder.

        Returns:
            Optional[Path]: The file in force, or None when neither scope holds it.
        """
        project_file = project_root / self.target_path(kind, name, AiToolScope.PROJECT)
        if project_file.is_file():
            return project_file
        declared = [spec.name for spec in self.scopes()]
        if kind in self.GLOBAL_KINDS and AiToolScope.GLOBAL in declared:
            global_file = home_root / self.GLOBAL_FOLDER / self.target_path(kind, name, AiToolScope.GLOBAL)
            if global_file.is_file():
                return global_file
        self.logger.debug("No %s file named %s is in force.", kind.value, name)
        return None

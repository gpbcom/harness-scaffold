from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.instruction.reader import InstructionReader
from hscaffold.extension.adapter.ai.claude.hook.mapping import ClaudeCodeHookMapping
from hscaffold.extension.adapter.ai.claude.instruction.reader import ClaudeCodeInstructionReader
from hscaffold.extension.adapter.ai.claude.output.output import ClaudeCodeOutputReader
from hscaffold.extension.adapter.ai.claude.rule.layout import ClaudeCodeRuleLayout
from hscaffold.extension.adapter.ai.claude.sandbox.sandbox import ClaudeCodeSandbox
from hscaffold.extension.adapter.ai.hook import HookMapping
from hscaffold.extension.adapter.ai.layout import RuleLayout
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.extension.adapter.ai.desktop.desktop import DesktopProfile
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.extension.adapter.ai.run.enums import AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec


class ClaudeCodeAdapter(AiToolAdapter[ClaudeCodeOutputReader]):
    """The adapter of Claude Code, which says what to write and where, and writes nothing itself.

    Attributes:
        ID (ClassVar[str]): ``claude-code``.
        DISPLAY_NAME (ClassVar[str]): ``Claude Code``.
        EXECUTABLE (ClassVar[str]): ``claude``.
        CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): Every capability but the rate-limit answer,
            the scheduled run and the conversation.
        CATALOG_PROVIDER (ClassVar[Optional[str]]): ``anthropic``, the catalogue that holds the models of the tiers.
        REASONING_ARGUMENTS (ClassVar[Tuple[str, ...]]): ``--effort`` and its value.
        TURN_ARGUMENTS (ClassVar[Tuple[str, ...]]): ``--max-turns`` and its value.
        TEMPLATE_PREFIX (ClassVar[str]): The prefix of the template ids.
        GLOBAL_ROOT (ClassVar[Optional[str]]): The root of the global scope.
        GLOBAL_FOLDER (ClassVar[str]): The folder of the global scope below the home folder.
        INSTRUCTIONS_FILE (ClassVar[str]): The instructions file.
        SETTINGS_PATH (ClassVar[str]): The settings file, at the project scope.
        CI_SETTINGS_PATH (ClassVar[str]): The settings file of the agents in CI.
        MCP_PATH (ClassVar[str]): The file of the MCP servers.
        MCP_NAME (ClassVar[str]): The name of the file of the MCP servers.
        LOCAL_SETTINGS_PATH (ClassVar[str]): The personal settings file, never written.
        WORKTREES_FOLDER (ClassVar[str]): The folder of the worktrees, never written.
        READ_ONLY_ALLOW (ClassVar[Tuple[str, ...]]): The only allow entries of the harness.
        WIDE_ALLOW_PATTERNS (ClassVar[Tuple[str, ...]]): The allow entries refused as wider than the read-only list.
        CI_DENY (ClassVar[Tuple[str, ...]]): The commands no agent in CI may run, as in the CI template.
        GUARD_ROLE_HOOK (ClassVar[str]): The name of the hook of the agents in CI.
        RULE_INDEX_NAME (ClassVar[str]): The name of the rule index.
        PROJECT_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the project scope holds.
        GLOBAL_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the global scope holds.
        INVOCATION_SETTING (ClassVar[Optional[Tuple[str, str]]]): ``disable-model-invocation: true``, which leaves a
            skill with side effects for the person to start.
        SKILL_DESCRIPTION_MAX (ClassVar[Optional[int]]): The length of a skill description Claude Code shows.
        QUESTION_SKILL_TEMPLATE (ClassVar[str]): The template of the skill that asks the person questions.
        QUESTION_TOOL_NOTE (ClassVar[str]): The section added to that skill, which names Claude Code's question tool.
        HOOK_EVENTS (ClassVar[Dict[str, str]]): The Claude Code event of each hook.
        HOOK_COMMAND_PREFIX (ClassVar[str]): The start of every hook command.
        TOOL_NAMES (ClassVar[Dict[AgentTool, Tuple[str, ...]]]): The tool names of each generic tool.
        OUTPUT_FORMAT (ClassVar[str]): The output format of a headless run.
        FORBIDDEN_ACTIONS (ClassVar[Tuple[str, ...]]): The actions an agent never takes.
        TOOL_FOLDERS (ClassVar[Dict[AiToolScope, Tuple[str, ...]]]): ``.claude`` at the project scope.
        FOLDER_EXCEPTIONS (ClassVar[Dict[AiToolScope, Tuple[str, ...]]]): The personal settings and the worktrees
            at the project scope.
        KEY_MANAGED_PATHS (ClassVar[Dict[AiToolScope, Tuple[str, ...]]]): The settings and MCP files at the
            project scope.
        INSTRUCTION_PATHS (ClassVar[Tuple[str, ...]]): ``CLAUDE.md`` and ``.claude``.
        LACKS (ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]): The rate-limit answer.
        DESKTOP_LACKS (ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]): The scheduled run and the
            conversation.
        SCHEDULER (ClassVar[str]): The name of the Claude desktop app's scheduled tasks.
        SCHEDULER_STEPS (ClassVar[Tuple[str, ...]]): The steps to schedule a task in the Claude desktop app.
        output_reader (ClaudeCodeOutputReader): The reader of the output of a headless run.
        sandbox (ClaudeCodeSandbox): The Bash sandbox of a headless run that writes.
        logger (Logger): Logger instance.

    Notes:
        - ``instruction_reader`` gives the ``ClaudeCodeInstructionReader``, which follows the ``@path`` includes.
        - Beside its desktop capabilities, Claude Code lacks only the rate-limit answer, since no recorded answer
          exists.
        - The desktop capabilities are those the vendor documented on 2026-12-29 (REQ-T05-13): the plugin and the
          MCP file in https://code.claude.com/docs/en/plugins-reference.md, the ``Notification`` event in
          https://code.claude.com/docs/en/hooks.md, scheduled tasks in
          https://code.claude.com/docs/en/desktop-scheduled-tasks.md and conversations in
          https://code.claude.com/docs/en/cli-reference.md.
        - The person schedules a task once: no run is created by file or API, so the profile names the scheduler and
          its steps and still lacks ``scheduled-run``. The steps say only what REQ-T13-12 quotes of the vendor's page.
        - The agents and skills are those of the neutral packs: agents at ``.claude/agents/<kind>.md``, skills and
          the skill of each harness command a person runs at ``.claude/skills/<name>/SKILL.md``.
        - The neutral skills name no tool, so ``finish_file`` adds the question tool to the interview skill.
        - A headless run that may edit, write or run a shell command gets Claude Code's Bash sandbox through
          ``--settings``, for that run only. A read-only run stays limited by its tool list.
        - Where the sandbox cannot run, ``lacks_for`` reports a ``tool-limits`` lack and the run goes on without it,
          but **a run whose sandbox is required is refused**. ``lacks`` does not depend on the machine.
    """

    ID: ClassVar[str] = "claude-code"
    DISPLAY_NAME: ClassVar[str] = "Claude Code"
    EXECUTABLE: ClassVar[str] = "claude"
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(AdapterCapability) - {
        AdapterCapability.RATE_LIMIT_ANSWER,
        AdapterCapability.SCHEDULED_RUN,
        AdapterCapability.CONVERSATION,
    }
    CATALOG_PROVIDER: ClassVar[Optional[str]] = "anthropic"
    REASONING_ARGUMENTS: ClassVar[Tuple[str, ...]] = ("--effort", "{value}")
    TURN_ARGUMENTS: ClassVar[Tuple[str, ...]] = ("--max-turns", "{value}")
    INVOCATION_SETTING: ClassVar[Optional[Tuple[str, str]]] = ("disable-model-invocation", "true")
    SKILL_DESCRIPTION_MAX: ClassVar[Optional[int]] = 1536
    QUESTION_SKILL_TEMPLATE: ClassVar[str] = "skill/interview"
    QUESTION_TOOL_NOTE: ClassVar[str] = "\n## Claude Code\n\n- Ask each question with the `AskUserQuestion` tool.\n"
    TEMPLATE_PREFIX: ClassVar[str] = "claude-code"
    GLOBAL_ROOT: ClassVar[Optional[str]] = "~/.claude"
    GLOBAL_FOLDER: ClassVar[str] = ".claude"
    INSTRUCTIONS_FILE: ClassVar[str] = "CLAUDE.md"
    SETTINGS_PATH: ClassVar[str] = ".claude/settings.json"
    CI_SETTINGS_PATH: ClassVar[str] = ".claude/ci/settings.json"
    MCP_PATH: ClassVar[str] = ".mcp.json"
    MCP_NAME: ClassVar[str] = "mcp"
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
    HOOK_EVENTS: ClassVar[Dict[str, str]] = {
        "guard-git": "PreToolUse",
        "guard-confirm": "PreToolUse",
        "guard-ownership": "PreToolUse",
        "format-edited": "PostToolUse",
        "check-touched": "SubagentStop",
        "sync-branches": "SessionStart",
        "notify": "Notification",
    }
    HOOK_COMMAND_PREFIX: ClassVar[str] = "hscaffold hook "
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
    TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]] = {AiToolScope.PROJECT: (GLOBAL_FOLDER,)}
    FOLDER_EXCEPTIONS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]] = {
        AiToolScope.PROJECT: (LOCAL_SETTINGS_PATH, WORKTREES_FOLDER)
    }
    KEY_MANAGED_PATHS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]] = {AiToolScope.PROJECT: (SETTINGS_PATH, MCP_PATH)}
    INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]] = (INSTRUCTIONS_FILE, GLOBAL_FOLDER)
    LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]] = (
        (
            AdapterCapability.RATE_LIMIT_ANSWER,
            "A rate-limited run ends as a failed run, and no hold is reported from the tool.",
            "Claude Code does not tell a rate-limit answer. "
            "A rate-limited run ends as a failed run, and no hold is reported from the tool.",
        ),
    )
    DESKTOP_LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]] = (
        (
            AdapterCapability.SCHEDULED_RUN,
            "board-schedule, which gives the steps and asks the app's chat after the person's yes.",
            "Creating a scheduled run by file or API is not documented for {name}. "
            "Replacement: board-schedule, which gives the steps and asks the app's chat after the person's yes.",
        ),
        (
            AdapterCapability.CONVERSATION,
            "Every ticket stays reachable by its ID, each report naming the ticket, its pull request and the skill "
            "to call, with claude --from-pr <number> for a ticket with a pull request.",
            "Creating a conversation that the app lists is not documented for {name}. "
            "Replacement: Every ticket stays reachable by its ID, each report naming the ticket, its pull request "
            "and the skill to call, with claude --from-pr <number> for a ticket with a pull request.",
        ),
    )

    SCHEDULER: ClassVar[str] = "Claude desktop app scheduled tasks"
    SCHEDULER_STEPS: ClassVar[Tuple[str, ...]] = (
        "Make the task in the form of the Scheduled page, or describe what you want in a local Desktop session.",
        "Schedule it at most once an hour in the form.",
        "Keep the app open and the computer awake, since a local task runs only then.",
        "Change its schedule, folder or enabled state through the Edit form, or ask Claude.",
    )

    def __init__(
        self,
        executable: Optional[str] = None,
        sandbox: Optional[ClaudeCodeSandbox] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the adapter.

        Args:
            executable (Optional[str]): The executable to run, looked up on ``PATH`` by default.
            sandbox (Optional[ClaudeCodeSandbox]): The sandbox of writing runs, the machine's by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(executable)
        self.logger = logger if logger else getLogger(__name__)
        self.output_reader = ClaudeCodeOutputReader()
        self.sandbox = sandbox if sandbox else ClaudeCodeSandbox()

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
            case FileKind.PERMISSIONS if name == self.MCP_NAME:
                path = self.MCP_PATH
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

    def _templates(self) -> List[Tuple[FileKind, str, str, bool]]:
        """List the kind, name, template id and repository-only flag of each file.

        Returns:
            List[Tuple[FileKind, str, str, bool]]: The instructions, the settings, the rule index, the CI settings
                and the MCP servers, in the order of the specification.
        """
        prefix = self.TEMPLATE_PREFIX
        rows: List[Tuple[FileKind, str, str, bool]] = [
            (FileKind.INSTRUCTIONS, self.INSTRUCTIONS_FILE, f"{prefix}/instructions", True),
            (FileKind.PERMISSIONS, "settings", f"{prefix}/settings", True),
            (FileKind.RULE, self.RULE_INDEX_NAME, f"{prefix}/rules/index", True),
            (FileKind.CI, "ci-settings", f"{prefix}/ci-settings", True),
            (FileKind.PERMISSIONS, self.MCP_NAME, f"{prefix}/mcp", True),
        ]
        self.logger.debug("Claude Code has %d files.", len(rows))
        return rows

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

        Raises:
            SEAdapterHeadlessUnavailable: When the run's sandbox is required and cannot run.
        """
        self.sandbox.check(request)
        arguments = [executable, "-p", "--model", model, "--output-format", self.OUTPUT_FORMAT]
        arguments.extend(self._reasoning_arguments(request))
        arguments.extend(self._turn_arguments(request))
        if request.settings_file:
            arguments.extend(["--settings", request.settings_file])
        names = self._tool_names(request)
        if names:
            arguments.extend(["--allowedTools", ",".join(names)])
        arguments.extend(self.sandbox.arguments(request))
        self.logger.debug("Claude Code command built with %d arguments.", len(arguments))
        return self._headless(arguments, request, request.prompt)

    ############################
    # Publicly Exposed Methods #
    ############################

    def lacks_for(self, request: AgentRequest) -> List[Lack]:
        """List the lacks one request meets, the sandbox's included.

        Args:
            request (AgentRequest): The request.

        Returns:
            List[Lack]: The lacks of every adapter, then the sandbox lack when a writing run cannot have it.
        """
        return super().lacks_for(request) + self.sandbox.lacks_for(request)

    def rule_layout(self) -> Optional[RuleLayout]:
        """Give the layout of the rules of the tool.

        Returns:
            Optional[RuleLayout]: A new ``ClaudeCodeRuleLayout``.
        """
        return ClaudeCodeRuleLayout()

    def instruction_reader(self) -> Optional[InstructionReader]:
        """Give the reader of the instruction files of the tool.

        Returns:
            Optional[InstructionReader]: A new ``ClaudeCodeInstructionReader``.
        """
        return ClaudeCodeInstructionReader()

    def hook_mapping(self) -> Optional[HookMapping]:
        """Give the mapping between Claude Code and the hooks.

        Returns:
            Optional[HookMapping]: A new ``ClaudeCodeHookMapping``.
        """
        return ClaudeCodeHookMapping()

    def desktop_profile(self) -> DesktopProfile:
        """Say what the desktop side of Claude Code offers, and what it lacks.

        Returns:
            DesktopProfile: The plugin, the MCP file, the notification event, the pull request hint and the
                scheduler with its steps, with one lack per row of ``DESKTOP_LACKS``.
        """
        self.logger.debug("Claude Code describes its desktop profile.")
        return DesktopProfile(
            plugin_manifest=".claude-plugin/plugin.json",
            plugin_marketplace=".claude-plugin/marketplace.json",
            mcp_file=self.MCP_PATH,
            mcp_key="mcpServers",
            notify_event=self.HOOK_EVENTS["notify"],
            pull_request_hint="claude --from-pr {number}",
            scheduler=self.SCHEDULER,
            scheduler_steps=list(self.SCHEDULER_STEPS),
            lacks=[
                Lack(capability=capability, replacement=replacement, message=message.format(name=self.DISPLAY_NAME))
                for capability, replacement, message in self.DESKTOP_LACKS
            ],
        )

    def templates(self) -> List[Template]:
        """List the templates of the adapter, sorted by id, then those of the command skills and of the skills.

        Returns:
            List[Template]: One template per file of the templates folder, one per harness command skill, then one
                per skill of the neutral pack.

        Raises:
            SESkillCatalogInvalid: When the catalogue of the harness commands is invalid.
            SESkillPackUnreadable: When the skills cannot be read.
            SESkillPackInvalid: When a skill is invalid.

        Notes:
            - An agent file has no template: it is rendered from the neutral pack by ``render_agent``.
        """
        folder = self._templates_folder()
        paths: Dict[str, str] = {
            "instructions": "instructions.md",
            "settings": "settings.json",
            "rules/index": "rules/index.md",
            "ci-settings": "ci/settings.json",
            "mcp": "mcp.json",
        }
        found = [
            Template(id=f"{self.TEMPLATE_PREFIX}/{key}", version=self.TEMPLATE_VERSION, path=folder / value)
            for key, value in paths.items()
        ]
        found.sort(key=lambda template: template.id)
        found.extend(self.command_templates())
        found.extend(self.skill_templates())
        self.logger.debug("Claude Code holds %d templates.", len(found))
        return found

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
        commands = self._hook_commands(settings)
        wired = {
            command[len(prefix) :].split()[0]
            for command in commands
            if command.startswith(prefix) and command[len(prefix) :].split()
        }
        if "guard-git" in wired and "guard-confirm" not in wired:
            problems.append("hook guard-confirm is missing beside guard-git")
        for command in commands:
            words = command[len(prefix) :].split()
            if command.startswith(prefix) and (not words or words[0] not in known):
                problems.append(f"hook command not in the catalogue: {command}")
        self.logger.debug("Claude Code settings hold %d problems.", len(problems))
        return sorted(problems)

    def finish_file(self, spec: FileSpec, text: str) -> str:
        """Shape the rendered text of a skill or command file for Claude Code.

        Args:
            spec (FileSpec): The file.
            text (str): The rendered text.

        Returns:
            str: The text finished by the base adapter, with the question tool named at the end of the interview skill.

        Raises:
            SESkillCatalogInvalid: When the catalogue of the harness commands is invalid.
            SESkillPackUnreadable: When the skills cannot be read.
            SESkillPackInvalid: When a skill is invalid.
        """
        finished = super().finish_file(spec, text)
        if spec.kind != FileKind.SKILL or spec.template != self.QUESTION_SKILL_TEMPLATE:
            self.logger.debug("Claude Code adds no tool name to %s.", spec.path)
            return finished
        self.logger.debug("Claude Code names its question tool in %s.", spec.path)
        return f"{finished.rstrip()}\n{self.QUESTION_TOOL_NOTE}"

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

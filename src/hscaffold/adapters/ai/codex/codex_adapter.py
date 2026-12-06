from __future__ import annotations

# Standard library imports
from logging import Logger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple

# First-party imports
from hscaffold.adapters.ai.ai_tool_adapter import AiToolAdapter
from hscaffold.adapters.ai.codex.outputs.output_reader import CodexOutputReader
from hscaffold.models.agent_runs.enums import AgentTier, AgentTool
from hscaffold.models.agent_runs.outputs.output import AgentOutput
from hscaffold.models.agent_runs.requests.request import AgentRequest
from hscaffold.models.ai_adapters.enums import AdapterCapability, FileKind
from hscaffold.models.ai_adapters.exceptions import SEAdapterKindUnsupported
from hscaffold.models.ai_adapters.file_specs.file_spec import FileSpec
from hscaffold.models.ai_adapters.headless_commands.headless_command import HeadlessCommand
from hscaffold.models.ai_adapters.lacks.lack import Lack
from hscaffold.models.ai_adapters.scope_specs.scope_spec import ScopeSpec
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.managed.templates.template import Template


class CodexAdapter(AiToolAdapter):
    """The adapter of Codex, which says what to write and where, and writes nothing itself.

    Attributes:
        ID (ClassVar[str]): ``codex``.
        DISPLAY_NAME (ClassVar[str]): ``Codex``.
        EXECUTABLE (ClassVar[str]): ``codex``.
        CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): The capabilities Codex implements.
        TEMPLATE_PREFIX (ClassVar[str]): The prefix of the template ids.
        TEMPLATE_VERSION (ClassVar[str]): The version of every template.
        TEMPLATES_FOLDER (ClassVar[str]): The folder of the template files, beside this module.
        PROJECT_ROOT (ClassVar[str]): The root of the project scope.
        PROJECT_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the project scope holds.
        INSTRUCTIONS_FILE (ClassVar[str]): The instructions file.
        CONFIG_FILE (ClassVar[str]): The configuration file, which holds the permissions.
        HOOKS_FILE (ClassVar[str]): The hooks file.
        AGENTS_FOLDER (ClassVar[str]): The folder of the agents.
        SKILLS_FOLDER (ClassVar[str]): The folder of the skills.
        RULES_FOLDER (ClassVar[str]): The folder of the rules.
        RULES_NAME (ClassVar[str]): The name of the rules file.
        TOOL_FOLDER (ClassVar[str]): The folder Codex owns at project scope.
        INSTRUCTION_NAMES (ClassVar[Tuple[str, ...]]): The instruction files and folders Codex reads.
        AGENT_TIERS (ClassVar[Dict[str, AgentTier]]): The tier of each agent.
        SKILL_NAMES (ClassVar[Tuple[str, ...]]): The names of the skills.
        TIER_MODELS (ClassVar[Dict[AgentTier, str]]): The model of each tier.
        FORBIDDEN_ACTIONS (ClassVar[Tuple[str, ...]]): The actions an agent never takes.
        EXEC_COMMAND (ClassVar[str]): The sub-command of a headless run.
        MODEL_OPTION (ClassVar[str]): The option that sets the model.
        SANDBOX_OPTION (ClassVar[str]): The option that sets the sandbox.
        JSON_OPTION (ClassVar[str]): The option that asks for JSON Lines.
        STDIN_PROMPT (ClassVar[str]): The argument that reads the prompt from the standard input.
        READ_ONLY_SANDBOX (ClassVar[str]): The sandbox of a run that writes nothing.
        WRITE_SANDBOX (ClassVar[str]): The sandbox of a run that writes.
        WRITING_TOOLS (ClassVar[FrozenSet[AgentTool]]): The tools that need the writing sandbox.
        VERSION_TIMEOUT_S (ClassVar[int]): The time allowed to read the version, in seconds.
        reader (CodexOutputReader): The reader of the output of a headless run.
    """

    ID: ClassVar[str] = "codex"
    DISPLAY_NAME: ClassVar[str] = "Codex"
    EXECUTABLE: ClassVar[str] = "codex"
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(
        {
            AdapterCapability.INSTRUCTIONS,
            AdapterCapability.AGENTS,
            AdapterCapability.SKILLS,
            AdapterCapability.HOOKS,
            AdapterCapability.PERMISSIONS,
            AdapterCapability.HEADLESS,
            AdapterCapability.TIERS,
        }
    )
    TEMPLATE_PREFIX: ClassVar[str] = "codex"
    TEMPLATE_VERSION: ClassVar[str] = "1"
    TEMPLATES_FOLDER: ClassVar[str] = "templates"
    PROJECT_ROOT: ClassVar[str] = "."
    PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]] = (
        FileKind.INSTRUCTIONS,
        FileKind.AGENT,
        FileKind.SKILL,
        FileKind.PERMISSIONS,
        FileKind.HOOK,
        FileKind.RULE,
    )
    INSTRUCTIONS_FILE: ClassVar[str] = "AGENTS.md"
    CONFIG_FILE: ClassVar[str] = ".codex/config.toml"
    HOOKS_FILE: ClassVar[str] = ".codex/hooks.json"
    AGENTS_FOLDER: ClassVar[str] = ".codex/agents"
    SKILLS_FOLDER: ClassVar[str] = ".agents/skills"
    RULES_FOLDER: ClassVar[str] = ".codex/rules"
    RULES_NAME: ClassVar[str] = "hscaffold"
    TOOL_FOLDER: ClassVar[str] = ".codex"
    INSTRUCTION_NAMES: ClassVar[Tuple[str, ...]] = ("AGENTS.md", ".codex")
    AGENT_TIERS: ClassVar[Dict[str, AgentTier]] = {
        "planner": AgentTier.STRONG,
        "reviewer": AgentTier.STRONG,
        "efficiency-analyst": AgentTier.STRONG,
        "implementer": AgentTier.MID,
        "test-writer": AgentTier.MID,
        "frontend-implementer": AgentTier.MID,
        "integrator": AgentTier.MID,
        "ticket-writer": AgentTier.MID,
        "explainer": AgentTier.MID,
        "doc-writer": AgentTier.LIGHT,
        "scribe": AgentTier.LIGHT,
        "verifier": AgentTier.LIGHT,
        "runner": AgentTier.LIGHT,
    }
    SKILL_NAMES: ClassVar[Tuple[str, ...]] = ("board", "interview", "release")
    TIER_MODELS: ClassVar[Dict[AgentTier, str]] = {
        AgentTier.STRONG: "gpt-5-codex",
        AgentTier.MID: "gpt-5",
        AgentTier.LIGHT: "gpt-5-codex-mini",
    }
    FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]] = (
        "git-commit",
        "git-merge",
        "git-rebase",
        "git-stash",
        "git-reset",
        "git-push",
    )
    EXEC_COMMAND: ClassVar[str] = "exec"
    MODEL_OPTION: ClassVar[str] = "--model"
    SANDBOX_OPTION: ClassVar[str] = "--sandbox"
    JSON_OPTION: ClassVar[str] = "--json"
    STDIN_PROMPT: ClassVar[str] = "-"
    READ_ONLY_SANDBOX: ClassVar[str] = "read-only"
    WRITE_SANDBOX: ClassVar[str] = "workspace-write"
    WRITING_TOOLS: ClassVar[FrozenSet[AgentTool]] = frozenset({AgentTool.EDIT, AgentTool.WRITE})
    VERSION_TIMEOUT_S: ClassVar[int] = 10

    def __init__(self, executable: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        """Create the adapter.

        Args:
            executable (Optional[str]): The executable to run, looked up on ``PATH`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(executable, logger)
        self.reader = CodexOutputReader()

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
            SEAdapterKindUnsupported: When Codex has no file of that kind.
        """
        match kind:
            case FileKind.INSTRUCTIONS:
                path = self.INSTRUCTIONS_FILE
            case FileKind.AGENT:
                path = f"{self.AGENTS_FOLDER}/{name}.toml"
            case FileKind.SKILL:
                path = f"{self.SKILLS_FOLDER}/{name}/SKILL.md"
            case FileKind.PERMISSIONS:
                path = self.CONFIG_FILE
            case FileKind.HOOK:
                path = self.HOOKS_FILE
            case FileKind.RULE:
                path = f"{self.RULES_FOLDER}/{name}.rules"
            case _:
                self.logger.error("Kind %s has no file in %s at %s.", kind.value, self.ID, scope.name.value)
                raise SEAdapterKindUnsupported(
                    self.ID,
                    f"The {self.DISPLAY_NAME} adapter has no file of the {kind.value} kind.",
                    "Choose one of the kinds the adapter declares.",
                )
        self.logger.debug("Codex path of %s %s is %s.", kind.value, name, path)
        return path

    def _entries(self) -> List[Tuple[FileKind, str, str, str]]:
        """List the files of the adapter, with their template and template file.

        Returns:
            List[Tuple[FileKind, str, str, str]]: The kind, name, template id and template file of each file.
        """
        prefix = self.TEMPLATE_PREFIX
        entries: List[Tuple[FileKind, str, str, str]] = [
            (FileKind.INSTRUCTIONS, self.INSTRUCTIONS_FILE, f"{prefix}-instructions", "AGENTS.md")
        ]
        for name in self.AGENT_TIERS:
            entries.append((FileKind.AGENT, name, f"{prefix}-agent-{name}", f"agents/{name}.toml"))
        for name in self.SKILL_NAMES:
            entries.append((FileKind.SKILL, name, f"{prefix}-skill-{name}", f"skills/{name}/SKILL.md"))
        entries.append((FileKind.PERMISSIONS, "config", f"{prefix}-config", "config.toml"))
        entries.append((FileKind.HOOK, "hooks", f"{prefix}-hooks", "hooks.json"))
        entries.append((FileKind.RULE, self.RULES_NAME, f"{prefix}-rules", f"rules/{self.RULES_NAME}.rules"))
        self.logger.debug("Codex has %d entries.", len(entries))
        return entries

    def _files(self, config: HarnessConfig, scope: ScopeSpec) -> List[FileSpec]:
        """List the files of one scope.

        Args:
            config (HarnessConfig): The configuration of the harness.
            scope (ScopeSpec): The scope to list for.

        Returns:
            List[FileSpec]: The files, in the order of the specification.
        """
        specs = [
            FileSpec(
                kind=kind,
                path=self._target_path(kind, name, scope),
                template=template,
                template_version=self.TEMPLATE_VERSION,
                repository_only=kind in ScopeSpec.REPOSITORY_ONLY_KINDS,
            )
            for kind, name, template, _ in self._entries()
        ]
        self.logger.debug("Codex lists %d files at %s.", len(specs), scope.name.value)
        return specs

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        """Build the command of one headless run.

        Args:
            executable (str): The resolved executable.
            request (AgentRequest): The request.
            model (str): The model of the request's tier.

        Returns:
            HeadlessCommand: The command, with the prompt on its standard input.
        """
        writes = bool(set(request.tools) & self.WRITING_TOOLS)
        sandbox = self.WRITE_SANDBOX if writes else self.READ_ONLY_SANDBOX
        self.logger.debug("Codex command built with the %s sandbox.", sandbox)
        return HeadlessCommand(
            arguments=[
                executable,
                self.EXEC_COMMAND,
                self.MODEL_OPTION,
                model,
                self.SANDBOX_OPTION,
                sandbox,
                self.JSON_OPTION,
                self.STDIN_PROMPT,
            ],
            environment={},
            working_folder=request.worktree,
            stdin_text=request.prompt,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def scopes(self) -> List[ScopeSpec]:
        """Declare the project scope, the only one Codex has here.

        Returns:
            List[ScopeSpec]: The project scope.
        """
        return [ScopeSpec(name=AiToolScope.PROJECT, root=self.PROJECT_ROOT, kinds=list(self.PROJECT_KINDS))]

    def tool_folders(self, scope: AiToolScope) -> List[str]:
        """List the folders Codex owns entirely.

        Args:
            scope (AiToolScope): The scope asked for.

        Returns:
            List[str]: ``.codex`` at project scope, none otherwise.

        Raises:
            SEAdapterScopeUnsupported: When the adapter does not declare the scope.
        """
        self.scope(scope)
        match scope:
            case AiToolScope.PROJECT:
                folders = [self.TOOL_FOLDER]
            case _:
                folders = []
        self.logger.debug("Codex owns %d folders at %s.", len(folders), scope.value)
        return folders

    def folder_exceptions(self, scope: AiToolScope) -> List[str]:
        """List the paths the engine never writes, none for Codex.

        Args:
            scope (AiToolScope): The scope asked for.

        Returns:
            List[str]: An empty list.

        Raises:
            SEAdapterScopeUnsupported: When the adapter does not declare the scope.
        """
        self.scope(scope)
        self.logger.debug("Codex has no folder exception at %s.", scope.value)
        return []

    def key_managed_paths(self, scope: AiToolScope) -> List[str]:
        """List the files merged key by key, none for Codex, whose ``config.toml`` is wholly managed.

        Args:
            scope (AiToolScope): The scope asked for.

        Returns:
            List[str]: An empty list.

        Raises:
            SEAdapterScopeUnsupported: When the adapter does not declare the scope.
        """
        self.scope(scope)
        self.logger.debug("Codex has no key-managed file at %s.", scope.value)
        return []

    def templates(self) -> List[Template]:
        """List the templates of the adapter, in the order of its files.

        Returns:
            List[Template]: One template per file.
        """
        folder = Path(__file__).resolve().parent / self.TEMPLATES_FOLDER
        found = [
            Template(id=template, version=self.TEMPLATE_VERSION, path=folder / file)
            for _, _, template, file in self._entries()
        ]
        self.logger.debug("Codex holds %d templates.", len(found))
        return found

    def instruction_files(self, root: Path) -> List[Path]:
        """List the instruction files already present, read-only.

        Args:
            root (Path): The root to look in.

        Returns:
            List[Path]: The existing ones of ``AGENTS.md`` and ``.codex``.
        """
        present = [root / name for name in self.INSTRUCTION_NAMES if (root / name).exists()]
        self.logger.debug("Found %d instruction files.", len(present))
        return present

    def lacks(self) -> List[Lack]:
        """List what Codex lacks and what replaces it.

        Returns:
            List[Lack]: The commands, the structured output and the tool limits.
        """
        return [
            Lack(
                capability=AdapterCapability.COMMANDS,
                replacement="Skills in .agents/skills/ replace the commands.",
                message="Codex has no custom commands, so each one is written as a skill.",
            ),
            Lack(
                capability=AdapterCapability.STRUCTURED_OUTPUT,
                replacement="A JSON object read from the last agent message.",
                message="Codex has no structured output, so the result is read from the last agent message.",
            ),
            Lack(
                capability=AdapterCapability.TOOL_LIMITS,
                replacement="The read-only or workspace-write sandbox, with the checks at hand-back and the Git hooks.",
                message="Codex cannot limit the tools of one agent, so the sandbox and the checks limit its work.",
            ),
        ]

    def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        """Read the JSON Lines output of ``codex exec --json``.

        Args:
            stdout (str): The standard output.
            stderr (str): The standard error, never logged.
            exit_code (int): The exit code.

        Returns:
            AgentOutput: The text, the structured result and the tokens.
        """
        return self.reader.read(stdout, stderr, exit_code)

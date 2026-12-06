from __future__ import annotations

# Standard library imports
from logging import Logger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple

# First-party imports
from hscaffold.adapters.ai.ai_tool_adapter import AiToolAdapter
from hscaffold.adapters.ai.cursor.outputs.output_reader import CursorOutputReader
from hscaffold.models.agent_runs.enums import AgentTier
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


class CursorAdapter(AiToolAdapter):
    """The adapter of Cursor, which says what to write and where, and writes nothing itself.

    Attributes:
        ID (ClassVar[str]): ``cursor``.
        DISPLAY_NAME (ClassVar[str]): ``Cursor``.
        EXECUTABLE (ClassVar[str]): The executable of Cursor's agent.
        CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): The capabilities Cursor implements.
        PROJECT_ROOT (ClassVar[str]): The root of the project scope.
        INSTRUCTIONS_FILE (ClassVar[str]): The instructions file.
        EDITOR_FOLDER (ClassVar[str]): The folder of the editor's files.
        COMMAND_LINE_FOLDER (ClassVar[str]): The folder of the command line's files.
        TEMPLATES_FOLDER (ClassVar[str]): The folder of the template files, beside this module.
        PROJECT_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the project scope holds.
        TEMPLATE_VERSION (ClassVar[str]): The version of every template.
        TEMPLATES (ClassVar[Tuple[Tuple[FileKind, str, str, str, bool], ...]]): The kind, name, path, template id
            and repository-only flag of each file.
        DEFAULT_MODEL (ClassVar[str]): The one model every tier maps to.
        TIER_MODELS (ClassVar[Dict[AgentTier, str]]): The model of each tier.
        FORBIDDEN_ACTIONS (ClassVar[Tuple[str, ...]]): The actions an agent never takes.
        LACKS (ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]): The capability, replacement and message
            of each lack.
        output_reader (CursorOutputReader): The reader of the output of a headless run.
    """

    ID: ClassVar[str] = "cursor"
    DISPLAY_NAME: ClassVar[str] = "Cursor"
    EXECUTABLE: ClassVar[str] = "grok"
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(
        {
            AdapterCapability.INSTRUCTIONS,
            AdapterCapability.AGENTS,
            AdapterCapability.SKILLS,
            AdapterCapability.COMMANDS,
            AdapterCapability.HOOKS,
            AdapterCapability.PERMISSIONS,
            AdapterCapability.HEADLESS,
        }
    )
    PROJECT_ROOT: ClassVar[str] = "."
    INSTRUCTIONS_FILE: ClassVar[str] = "AGENTS.md"
    EDITOR_FOLDER: ClassVar[str] = ".cursor"
    COMMAND_LINE_FOLDER: ClassVar[str] = ".grok"
    TEMPLATES_FOLDER: ClassVar[str] = "templates"
    PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]] = (
        FileKind.INSTRUCTIONS,
        FileKind.RULE,
        FileKind.AGENT,
        FileKind.SKILL,
        FileKind.COMMAND,
        FileKind.HOOK,
        FileKind.PERMISSIONS,
    )
    TEMPLATE_VERSION: ClassVar[str] = "1"
    TEMPLATES: ClassVar[Tuple[Tuple[FileKind, str, str, str, bool], ...]] = (
        (FileKind.INSTRUCTIONS, "agents", "AGENTS.md", "cursor-instructions", False),
        (FileKind.RULE, "cursor-hscaffold", ".cursor/rules/hscaffold.mdc", "cursor-rule-hscaffold", True),
        (FileKind.RULE, "grok-hscaffold", ".grok/rules/hscaffold.md", "grok-rule-hscaffold", True),
        (FileKind.AGENT, "planner", ".cursor/agents/planner.md", "cursor-agent-planner", False),
        (FileKind.AGENT, "implementer", ".cursor/agents/implementer.md", "cursor-agent-implementer", False),
        (FileKind.SKILL, "cursor-hscaffold", ".cursor/skills/hscaffold/SKILL.md", "cursor-skill-hscaffold", False),
        (FileKind.SKILL, "grok-hscaffold", ".grok/skills/hscaffold/SKILL.md", "grok-skill-hscaffold", False),
        (FileKind.COMMAND, "ticket-plan", ".cursor/commands/ticket-plan.md", "cursor-command-ticket-plan", False),
        (FileKind.COMMAND, "ticket-run", ".cursor/commands/ticket-run.md", "cursor-command-ticket-run", False),
        (FileKind.HOOK, "cursor-hooks", ".cursor/hooks.json", "cursor-hooks", True),
        (FileKind.HOOK, "grok-hooks", ".grok/hooks/hscaffold.json", "grok-hooks", True),
        (FileKind.PERMISSIONS, "cursor-mcp", ".cursor/mcp.json", "cursor-mcp", True),
        (FileKind.PERMISSIONS, "grok-config", ".grok/config.toml", "grok-config", True),
    )
    DEFAULT_MODEL: ClassVar[str] = "default"
    TIER_MODELS: ClassVar[Dict[AgentTier, str]] = {
        AgentTier.STRONG: "default",
        AgentTier.MID: "default",
        AgentTier.LIGHT: "default",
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
            AdapterCapability.STRUCTURED_OUTPUT,
            "The orchestrator reads the answer text and parses it as the result when it is one JSON object.",
            "Cursor cannot hold its answer to a JSON schema while its command line is not settled (Q9).",
        ),
        (
            AdapterCapability.TIERS,
            "Every tier runs on the model chosen in Cursor itself.",
            "Cursor has no model per tier in the harness while its model names are not settled.",
        ),
        (
            AdapterCapability.TOOL_LIMITS,
            "The permissions of .grok/config.toml and the guard hooks of .cursor/hooks.json and .grok/hooks/ "
            "refuse the forbidden actions, and the checks at hand-back catch the rest.",
            "Cursor has no tool list per agent or per run.",
        ),
    )

    def __init__(self, executable: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        """Create the adapter.

        Args:
            executable (Optional[str]): The executable to run, looked up on ``PATH`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(executable, logger)
        self.output_reader = CursorOutputReader()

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
            SEAdapterKindUnsupported: When Cursor has no file of that kind.
        """
        for row_kind, row_name, row_path, _, _ in self.TEMPLATES:
            if row_kind == kind and row_name == name:
                self.logger.debug("Cursor path of %s %s is %s.", kind.value, name, row_path)
                return row_path
        match kind:
            case FileKind.INSTRUCTIONS:
                path = self.INSTRUCTIONS_FILE
            case FileKind.RULE:
                path = f"{self.EDITOR_FOLDER}/rules/{name}.mdc"
            case FileKind.AGENT:
                path = f"{self.EDITOR_FOLDER}/agents/{name}.md"
            case FileKind.SKILL:
                path = f"{self.EDITOR_FOLDER}/skills/{name}/SKILL.md"
            case FileKind.COMMAND:
                path = f"{self.EDITOR_FOLDER}/commands/{name}.md"
            case FileKind.HOOK:
                path = f"{self.EDITOR_FOLDER}/hooks.json"
            case FileKind.PERMISSIONS:
                path = f"{self.COMMAND_LINE_FOLDER}/config.toml"
            case _:
                self.logger.error("Kind %s has no file in %s at %s.", kind.value, self.ID, scope.name.value)
                raise SEAdapterKindUnsupported(
                    self.ID,
                    f"The {self.DISPLAY_NAME} adapter has no file of the {kind.value} kind.",
                    "Choose one of the kinds the adapter declares.",
                )
        self.logger.debug("Cursor path of %s %s is %s.", kind.value, name, path)
        return path

    def _files(self, config: HarnessConfig, scope: ScopeSpec) -> List[FileSpec]:
        """List the files of one scope.

        Args:
            config (HarnessConfig): The configuration of the harness, which is not read.
            scope (ScopeSpec): The scope to list for.

        Returns:
            List[FileSpec]: The files, in the order of ``TEMPLATES``.
        """
        specs = [
            FileSpec(
                kind=kind,
                path=path,
                template=template,
                template_version=self.TEMPLATE_VERSION,
                repository_only=repository_only,
            )
            for kind, _, path, template, repository_only in self.TEMPLATES
        ]
        self.logger.debug("Cursor lists %d files at %s.", len(specs), scope.name.value)
        return specs

    def _version(self, executable: str) -> Optional[str]:
        """Give no version, as no argument of the command line is written while Q9 is open.

        Args:
            executable (str): The resolved executable, which is not run.

        Returns:
            Optional[str]: Always ``None``.
        """
        return None

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        """Build the command of one headless run, the executable alone.

        Args:
            executable (str): The resolved executable.
            request (AgentRequest): The request.
            model (str): The model of the request's tier, which is not written.

        Returns:
            HeadlessCommand: The command, with the prompt on its standard input.
        """
        self.logger.debug("Cursor command built with no argument.")
        return HeadlessCommand(
            arguments=[executable],
            environment={},
            working_folder=request.worktree,
            stdin_text=request.prompt,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def scopes(self) -> List[ScopeSpec]:
        """Declare the project scope, the only one Cursor has here.

        Returns:
            List[ScopeSpec]: The project scope.
        """
        return [ScopeSpec(name=AiToolScope.PROJECT, root=self.PROJECT_ROOT, kinds=list(self.PROJECT_KINDS))]

    def tool_folders(self, scope: AiToolScope) -> List[str]:
        """List the folders Cursor owns entirely.

        Args:
            scope (AiToolScope): The scope asked for.

        Returns:
            List[str]: The editor's folder and the command line's folder.

        Raises:
            SEAdapterScopeUnsupported: When the scope is not declared.
        """
        self.scope(scope)
        self.logger.debug("Cursor owns %s and %s.", self.EDITOR_FOLDER, self.COMMAND_LINE_FOLDER)
        return [self.EDITOR_FOLDER, self.COMMAND_LINE_FOLDER]

    def folder_exceptions(self, scope: AiToolScope) -> List[str]:
        """List the paths the engine never writes, none for Cursor.

        Args:
            scope (AiToolScope): The scope asked for.

        Returns:
            List[str]: An empty list.

        Raises:
            SEAdapterScopeUnsupported: When the scope is not declared.
        """
        self.scope(scope)
        self.logger.debug("Cursor has no folder exception.")
        return []

    def key_managed_paths(self, scope: AiToolScope) -> List[str]:
        """List the JSON files merged key by key, none for Cursor.

        Args:
            scope (AiToolScope): The scope asked for.

        Returns:
            List[str]: An empty list.

        Raises:
            SEAdapterScopeUnsupported: When the scope is not declared.
        """
        self.scope(scope)
        self.logger.debug("Cursor has no key-managed path.")
        return []

    def instruction_files(self, root: Path) -> List[Path]:
        """List the instruction and agent files already present, read-only.

        Args:
            root (Path): The root to look in.

        Returns:
            List[Path]: ``AGENTS.md``, then the rules of ``.cursor``, the rules of ``.grok`` and the agents.
        """
        found: List[Path] = []
        file = root / self.INSTRUCTIONS_FILE
        if file.is_file():
            found.append(file)
        groups = (
            (root / self.EDITOR_FOLDER / "rules", "*.mdc"),
            (root / self.COMMAND_LINE_FOLDER / "rules", "*.md"),
            (root / self.EDITOR_FOLDER / "agents", "*.md"),
        )
        for folder, pattern in groups:
            if folder.is_dir():
                found.extend(sorted((item for item in folder.glob(pattern) if item.is_file()), key=lambda p: p.name))
        self.logger.debug("Found %d instruction files.", len(found))
        return found

    def lacks(self) -> List[Lack]:
        """List what Cursor lacks and what replaces it.

        Returns:
            List[Lack]: The structured output, the tiers and the tool limits.
        """
        return [
            Lack(capability=capability, replacement=replacement, message=message)
            for capability, replacement, message in self.LACKS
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

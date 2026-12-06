from __future__ import annotations

# Standard library imports
from logging import Logger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple

# First-party imports
from hscaffold.adapters.ai.ai_tool_adapter import AiToolAdapter
from hscaffold.adapters.ai.gemini.outputs.output_reader import GeminiOutputReader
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


class GeminiAdapter(AiToolAdapter):
    """The adapter of Gemini CLI, which says what to write and where, and writes nothing itself.

    Attributes:
        ID (ClassVar[str]): ``gemini``.
        DISPLAY_NAME (ClassVar[str]): ``Gemini CLI``.
        EXECUTABLE (ClassVar[str]): ``gemini``.
        CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): Every capability but the structured output.
        PROJECT_ROOT (ClassVar[str]): The root of the project scope.
        GLOBAL_ROOT (ClassVar[str]): The root of the global scope.
        TOOL_FOLDER (ClassVar[str]): The folder of the tool files at the project scope.
        INSTRUCTIONS_FILE (ClassVar[str]): The instructions file.
        TEMPLATES_FOLDER (ClassVar[str]): The folder of the template files, beside this module.
        PROJECT_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the project scope holds.
        GLOBAL_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the global scope holds.
        SCOPE_PRECEDENCE (ClassVar[Tuple[AiToolScope, ...]]): The order the scopes are read in, the first winning.
        TEMPLATE_VERSION (ClassVar[str]): The version of every template.
        TEMPLATES (ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]]): The kind, name, template id and
            repository-only flag of each file.
        TIER_MODELS (ClassVar[Dict[AgentTier, str]]): The model of each tier.
        TOOL_NAMES (ClassVar[Dict[AgentTool, Tuple[str, ...]]]): The Gemini CLI tools of each agent tool.
        PROMPT_OPTION (ClassVar[str]): The option that gives the prompt.
        MODEL_OPTION (ClassVar[str]): The option that sets the model.
        OUTPUT_FORMAT_OPTION (ClassVar[str]): The option that sets the output format.
        OUTPUT_FORMAT (ClassVar[str]): The output format asked for.
        ALLOWED_TOOLS_OPTION (ClassVar[str]): The option that lists the allowed tools.
        VERSION_TIMEOUT_S (ClassVar[int]): The time allowed to read the version, in seconds.
        FORBIDDEN_ACTIONS (ClassVar[Tuple[str, ...]]): The actions an agent never takes.
        output_reader (GeminiOutputReader): The reader of the output of a headless run.
    """

    ID: ClassVar[str] = "gemini"
    DISPLAY_NAME: ClassVar[str] = "Gemini CLI"
    EXECUTABLE: ClassVar[str] = "gemini"
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(AdapterCapability) - {
        AdapterCapability.STRUCTURED_OUTPUT
    }
    PROJECT_ROOT: ClassVar[str] = "."
    GLOBAL_ROOT: ClassVar[str] = "~/.gemini"
    TOOL_FOLDER: ClassVar[str] = ".gemini"
    INSTRUCTIONS_FILE: ClassVar[str] = "GEMINI.md"
    TEMPLATES_FOLDER: ClassVar[str] = "templates"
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
    TEMPLATE_VERSION: ClassVar[str] = "1"
    TEMPLATES: ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]] = (
        (FileKind.INSTRUCTIONS, "gemini", "gemini-instructions", False),
        (FileKind.PERMISSIONS, "settings", "gemini-settings", True),
        (FileKind.AGENT, "planner", "gemini-agent-planner", False),
        (FileKind.AGENT, "implementer", "gemini-agent-implementer", False),
        (FileKind.SKILL, "hscaffold", "gemini-skill-hscaffold", False),
        (FileKind.COMMAND, "ticket-plan", "gemini-command-ticket-plan", False),
        (FileKind.COMMAND, "ticket-run", "gemini-command-ticket-run", False),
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

    def __init__(self, executable: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        """Create the adapter.

        Args:
            executable (Optional[str]): The executable to run, looked up on ``PATH`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(executable, logger)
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
                path = f"{self.TOOL_FOLDER}/settings.json"
            case _:
                self.logger.error("Kind %s has no file in %s at %s.", kind.value, self.ID, scope.name.value)
                raise SEAdapterKindUnsupported(
                    self.ID,
                    f"The {self.DISPLAY_NAME} adapter has no file of the {kind.value} kind.",
                    "Choose one of the kinds the adapter declares.",
                )
        self.logger.debug("Gemini path of %s %s is %s.", kind.value, name, path)
        return path

    def _files(self, config: HarnessConfig, scope: ScopeSpec) -> List[FileSpec]:
        """List the files of one scope, in the order of ``TEMPLATES``.

        Args:
            config (HarnessConfig): The configuration of the harness, not read.
            scope (ScopeSpec): The scope to list for.

        Returns:
            List[FileSpec]: The files of the kinds the scope holds, without the repository-only ones at the
                global scope.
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
            for kind, name, template, repository_only in self.TEMPLATES
            if kind in scope.kinds and not (repository_only and is_global)
        ]
        self.logger.debug("Gemini lists %d files at %s.", len(specs), scope.name.value)
        return specs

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
        names: List[str] = []
        for tool in request.tools:
            for name in self.TOOL_NAMES[tool]:
                if name not in names:
                    names.append(name)
        if names:
            arguments.extend([self.ALLOWED_TOOLS_OPTION, ",".join(names)])
        self.logger.debug("Gemini command built with %d allowed tools.", len(names))
        return HeadlessCommand(
            arguments=arguments,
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
            List[ScopeSpec]: The project scope, then the global one.
        """
        return [
            ScopeSpec(name=AiToolScope.PROJECT, root=self.PROJECT_ROOT, kinds=list(self.PROJECT_KINDS)),
            ScopeSpec(name=AiToolScope.GLOBAL, root=self.GLOBAL_ROOT, kinds=list(self.GLOBAL_KINDS)),
        ]

    def instruction_files(self, root: Path) -> List[Path]:
        """List the instruction files already present, read-only.

        Args:
            root (Path): The root to look in.

        Returns:
            List[Path]: ``GEMINI.md``, ``.gemini/GEMINI.md`` and the agents of ``.gemini/agents``, sorted by name.
        """
        candidates = [root / self.INSTRUCTIONS_FILE, root / self.TOOL_FOLDER / self.INSTRUCTIONS_FILE]
        present = [path for path in candidates if path.is_file()]
        agents = root / self.TOOL_FOLDER / "agents"
        if agents.is_dir():
            present.extend(sorted(agents.glob("*.md"), key=lambda path: path.name))
        self.logger.debug("Found %d instruction files.", len(present))
        return present

    def tool_folders(self, scope: AiToolScope) -> List[str]:
        """List the folders Gemini CLI owns entirely.

        Args:
            scope (AiToolScope): The scope asked for.

        Returns:
            List[str]: ``.gemini`` at the project scope, none at the global one.
        """
        self.scope(scope)
        match scope:
            case AiToolScope.PROJECT:
                folders = [self.TOOL_FOLDER]
            case _:
                folders = []
        self.logger.debug("Gemini tool folders at %s: %s.", scope.value, folders)
        return folders

    def folder_exceptions(self, scope: AiToolScope) -> List[str]:
        """List the paths the engine never writes in the Gemini CLI folder.

        Args:
            scope (AiToolScope): The scope asked for.

        Returns:
            List[str]: None.
        """
        self.scope(scope)
        self.logger.debug("Gemini has no folder exception at %s.", scope.value)
        return []

    def key_managed_paths(self, scope: AiToolScope) -> List[str]:
        """List the files managed key by key.

        Args:
            scope (AiToolScope): The scope asked for.

        Returns:
            List[str]: ``.gemini/settings.json`` at the project scope, none at the global one.
        """
        self.scope(scope)
        match scope:
            case AiToolScope.PROJECT:
                paths = [f"{self.TOOL_FOLDER}/settings.json"]
            case _:
                paths = []
        self.logger.debug("Gemini key-managed paths at %s: %s.", scope.value, paths)
        return paths

    def lacks(self) -> List[Lack]:
        """List what Gemini CLI lacks and what replaces it.

        Returns:
            List[Lack]: The structured output.
        """
        return [
            Lack(
                capability=AdapterCapability.STRUCTURED_OUTPUT,
                replacement="The orchestrator reads the JSON envelope of gemini -p --output-format json "  # noqa: E501
                "and parses the answer text as the result.",
                message="Gemini CLI cannot hold its answer to a JSON schema.",
            )
        ]

    def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        """Read the JSON output of ``gemini -p --output-format json``.

        Args:
            stdout (str): The standard output.
            stderr (str): The standard error, never logged.
            exit_code (int): The exit code.

        Returns:
            AgentOutput: The text, the structured result and the tokens.
        """
        return self.output_reader.read(stdout, stderr, exit_code)

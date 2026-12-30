from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple

# First-party imports
from hscaffold.core.instruction.reader import InstructionReader
from hscaffold.extension.adapter.ai.cursor.hook.mapping import CursorHookMapping
from hscaffold.extension.adapter.ai.cursor.instruction.reader import CursorInstructionReader
from hscaffold.extension.adapter.ai.cursor.output.output import CursorOutputReader
from hscaffold.extension.adapter.ai.cursor.rule.layout import CursorRuleLayout
from hscaffold.extension.adapter.ai.hook import HookMapping
from hscaffold.extension.adapter.ai.layout import RuleLayout
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.skill.command.command import HarnessCommand
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec


class CursorAdapter(AiToolAdapter[CursorOutputReader]):
    """The adapter of Cursor, which says what to write and where, and writes nothing itself.

    Attributes:
        ID (ClassVar[str]): ``cursor``.
        DISPLAY_NAME (ClassVar[str]): ``Cursor``.
        EXECUTABLE (ClassVar[str]): The executable of Cursor's agent.
        PROMPT_OPTION (ClassVar[str]): The option that runs one prompt headless, read from standard input.
        CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): The capabilities Cursor implements.
        INSTRUCTIONS_FILE (ClassVar[str]): The instructions file.
        EDITOR_FOLDER (ClassVar[str]): The folder of the editor's files.
        COMMAND_LINE_FOLDER (ClassVar[str]): The folder of the command line's files.
        PROJECT_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the project scope holds.
        TEMPLATES (ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]]): The kind, name, template id and
            repository-only flag of each file.
        PATHS (ClassVar[Dict[Tuple[FileKind, str], str]]): The path of each file of ``TEMPLATES``, by kind and name.
        TOOL_FOLDERS (ClassVar[Dict[AiToolScope, Tuple[str, ...]]]): The editor's folder and the command line's
            folder, at the project scope.
        KEY_MANAGED_PATHS (ClassVar[Dict[AiToolScope, Tuple[str, ...]]]): ``.cursor/mcp.json`` and
            ``.grok/config.toml`` at the project scope.
        INSTRUCTION_PATHS (ClassVar[Tuple[str, ...]]): ``AGENTS.md``.
        INSTRUCTION_GLOBS (ClassVar[Tuple[Tuple[str, str], ...]]): The rules of ``.cursor``, the rules of ``.grok``
            and the agents.
        DEFAULT_MODEL (ClassVar[str]): The one model every tier maps to.
        CATALOG_PROVIDER (ClassVar[Optional[str]]): ``cursor``, whose catalogue maps every tier to the one model.
        FORBIDDEN_ACTIONS (ClassVar[Tuple[str, ...]]): The actions an agent never takes.
        LACKS (ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]): The capability, replacement and message
            of each lack.
        output_reader (CursorOutputReader): The reader of the output of a headless run.
        logger (Logger): Logger instance.

    Notes:
        - ``instruction_reader`` gives the ``CursorInstructionReader``, which reads ``.mdc`` rule files and follows
          no include.
        - The ``cursor`` catalogue holds one model for every tier and no reasoning setting, and the command line has
          no option for a reasoning level or a turn limit, so the base reports both as lacks.
        - No folder exception. ``.cursor/mcp.json`` and ``.grok/config.toml`` are merged key by key with the team's
          keys.
        - Cursor and Grok Build are both served (Q14 open), so the skill of each harness command has two copies,
          ``cursor-<name>`` below ``.cursor/skills`` and ``grok-<name>`` below ``.grok/skills``.
        - The headless command line, ``grok -p`` with the prompt on stdin, is Proposed until Q9 is answered.
    """

    ID: ClassVar[str] = "cursor"
    DISPLAY_NAME: ClassVar[str] = "Cursor"
    EXECUTABLE: ClassVar[str] = "grok"
    PROMPT_OPTION: ClassVar[str] = "-p"
    CATALOG_PROVIDER: ClassVar[Optional[str]] = "cursor"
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
    INSTRUCTIONS_FILE: ClassVar[str] = "AGENTS.md"
    EDITOR_FOLDER: ClassVar[str] = ".cursor"
    COMMAND_LINE_FOLDER: ClassVar[str] = ".grok"
    PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]] = (
        FileKind.INSTRUCTIONS,
        FileKind.RULE,
        FileKind.AGENT,
        FileKind.SKILL,
        FileKind.COMMAND,
        FileKind.HOOK,
        FileKind.PERMISSIONS,
    )
    TEMPLATES: ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]] = (
        (FileKind.INSTRUCTIONS, "agents", "cursor-instructions", False),
        (FileKind.RULE, "cursor-hscaffold", "cursor-rule-hscaffold", True),
        (FileKind.RULE, "grok-hscaffold", "grok-rule-hscaffold", True),
        (FileKind.AGENT, "planner", "cursor-agent-planner", False),
        (FileKind.AGENT, "implementer", "cursor-agent-implementer", False),
        (FileKind.SKILL, "cursor-hscaffold", "cursor-skill-hscaffold", False),
        (FileKind.SKILL, "grok-hscaffold", "grok-skill-hscaffold", False),
        (FileKind.SKILL, "cursor-interview", "cursor-skill-interview", False),
        (FileKind.SKILL, "grok-interview", "grok-skill-interview", False),
        (FileKind.SKILL, "cursor-rule-add", "cursor-skill-rule-add", False),
        (FileKind.SKILL, "grok-rule-add", "grok-skill-rule-add", False),
        (FileKind.COMMAND, "ticket-plan", "cursor-command-ticket-plan", False),
        (FileKind.COMMAND, "ticket-run", "cursor-command-ticket-run", False),
        (FileKind.HOOK, "cursor-hooks", "cursor-hooks", True),
        (FileKind.HOOK, "grok-hooks", "grok-hooks", True),
        (FileKind.PERMISSIONS, "cursor-mcp", "cursor-mcp", True),
        (FileKind.PERMISSIONS, "grok-config", "grok-config", True),
    )
    PATHS: ClassVar[Dict[Tuple[FileKind, str], str]] = {
        (FileKind.INSTRUCTIONS, "agents"): "AGENTS.md",
        (FileKind.RULE, "cursor-hscaffold"): ".cursor/rules/hscaffold.mdc",
        (FileKind.RULE, "grok-hscaffold"): ".grok/rules/hscaffold.md",
        (FileKind.AGENT, "planner"): ".cursor/agents/planner.md",
        (FileKind.AGENT, "implementer"): ".cursor/agents/implementer.md",
        (FileKind.SKILL, "cursor-hscaffold"): ".cursor/skills/hscaffold/SKILL.md",
        (FileKind.SKILL, "grok-hscaffold"): ".grok/skills/hscaffold/SKILL.md",
        (FileKind.SKILL, "cursor-interview"): ".cursor/skills/interview/SKILL.md",
        (FileKind.SKILL, "grok-interview"): ".grok/skills/interview/SKILL.md",
        (FileKind.SKILL, "cursor-rule-add"): ".cursor/skills/rule-add/SKILL.md",
        (FileKind.SKILL, "grok-rule-add"): ".grok/skills/rule-add/SKILL.md",
        (FileKind.COMMAND, "ticket-plan"): ".cursor/commands/ticket-plan.md",
        (FileKind.COMMAND, "ticket-run"): ".cursor/commands/ticket-run.md",
        (FileKind.HOOK, "cursor-hooks"): ".cursor/hooks.json",
        (FileKind.HOOK, "grok-hooks"): ".grok/hooks/hscaffold.json",
        (FileKind.PERMISSIONS, "cursor-mcp"): ".cursor/mcp.json",
        (FileKind.PERMISSIONS, "grok-config"): ".grok/config.toml",
    }
    TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]] = {AiToolScope.PROJECT: (".cursor", ".grok")}
    KEY_MANAGED_PATHS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]] = {
        AiToolScope.PROJECT: (".cursor/mcp.json", ".grok/config.toml")
    }
    INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]] = ("AGENTS.md",)
    INSTRUCTION_GLOBS: ClassVar[Tuple[Tuple[str, str], ...]] = (
        (".cursor/rules", "*.mdc"),
        (".grok/rules", "*.md"),
        (".cursor/agents", "*.md"),
    )
    DEFAULT_MODEL: ClassVar[str] = "default"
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
        super().__init__(executable)
        self.logger = logger if logger else getLogger(__name__)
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
            str: The path of ``PATHS``, or for a name it does not list, the editor's path of the kind. A skill
                named ``cursor-<name>`` or ``grok-<name>`` goes to the folder ``<name>`` of the editor or of the
                command line.

        Raises:
            SEAdapterKindUnsupported: When Cursor has no file of that kind.
        """
        listed = self.PATHS.get((kind, name))
        if listed is not None:
            self.logger.debug("Cursor path of %s %s is %s.", kind.value, name, listed)
            return listed
        match kind:
            case FileKind.INSTRUCTIONS:
                path = self.INSTRUCTIONS_FILE
            case FileKind.RULE:
                path = f"{self.EDITOR_FOLDER}/rules/{name}.mdc"
            case FileKind.AGENT:
                path = f"{self.EDITOR_FOLDER}/agents/{name}.md"
            case FileKind.SKILL:
                folder = self.EDITOR_FOLDER
                skill = name.removeprefix("cursor-")
                if name.startswith("grok-"):
                    folder = self.COMMAND_LINE_FOLDER
                    skill = name.removeprefix("grok-")
                path = f"{folder}/skills/{skill}/SKILL.md"
            case FileKind.COMMAND:
                path = f"{self.EDITOR_FOLDER}/commands/{name}.md"
            case FileKind.HOOK:
                path = f"{self.EDITOR_FOLDER}/hooks.json"
            case FileKind.PERMISSIONS:
                path = f"{self.COMMAND_LINE_FOLDER}/config.toml"
            case _:
                raise self._unsupported(kind, scope)
        self.logger.debug("Cursor path of %s %s is %s.", kind.value, name, path)
        return path

    def _command_names(self, command: HarnessCommand) -> List[str]:
        """Give the file names of the copies of the skill of one command.

        Args:
            command (HarnessCommand): The command.

        Returns:
            List[str]: ``cursor-<name>`` for Cursor, then ``grok-<name>`` for Grok Build.
        """
        self.logger.debug("Cursor holds two copies of the skill of %s.", command.name)
        return [f"cursor-{command.name}", f"grok-{command.name}"]

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        """Build the command of one headless run, ``grok -p`` with the prompt on stdin.

        Args:
            executable (str): The resolved executable.
            request (AgentRequest): The request.
            model (str): The model of the request's tier, which is not written.

        Returns:
            HeadlessCommand: The command, with the prompt on its standard input.

        Notes:
            - The command line is Proposed until Q9 is answered.
            - The model and the tools are not written.
        """
        self.logger.debug("Cursor command built with the %s option.", self.PROMPT_OPTION)
        return self._headless([executable, self.PROMPT_OPTION], request, request.prompt)

    async def _version(self, executable: str) -> Optional[str]:
        """Give no version, as no argument of the command line is written while Q9 is open.

        Args:
            executable (str): The resolved executable, which is not run.

        Returns:
            Optional[str]: Always ``None``.
        """
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def rule_layout(self) -> Optional[RuleLayout]:
        """Give the layout of the rules of the tool.

        Returns:
            Optional[RuleLayout]: A new ``CursorRuleLayout``.
        """
        return CursorRuleLayout()

    def instruction_reader(self) -> Optional[InstructionReader]:
        """Give the reader of the instruction files of the tool.

        Returns:
            Optional[InstructionReader]: A new ``CursorInstructionReader``.
        """
        return CursorInstructionReader()

    def hook_mapping(self) -> Optional[HookMapping]:
        """Give the mapping between Cursor and the hooks.

        Returns:
            Optional[HookMapping]: A new ``CursorHookMapping``.
        """
        return CursorHookMapping()

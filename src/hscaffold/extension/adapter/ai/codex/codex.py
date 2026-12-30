from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple

# First-party imports
from hscaffold.core.instruction.reader import InstructionReader
from hscaffold.extension.adapter.ai.codex.hook.mapping import CodexHookMapping
from hscaffold.extension.adapter.ai.codex.instruction.reader import CodexInstructionReader
from hscaffold.extension.adapter.ai.codex.output.output import CodexOutputReader
from hscaffold.extension.adapter.ai.codex.rule.layout import CodexRuleLayout
from hscaffold.extension.adapter.ai.hook import HookMapping
from hscaffold.extension.adapter.ai.layout import RuleLayout
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec


class CodexAdapter(AiToolAdapter[CodexOutputReader]):
    """The adapter of Codex, which says what to write and where, and writes nothing itself.

    Attributes:
        ID (ClassVar[str]): ``codex``.
        DISPLAY_NAME (ClassVar[str]): ``Codex``.
        EXECUTABLE (ClassVar[str]): ``codex``.
        CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): The capabilities Codex implements.
        CATALOG_PROVIDER (ClassVar[Optional[str]]): ``openai``, the catalogue that holds the models of the tiers.
        REASONING_ARGUMENTS (ClassVar[Tuple[str, ...]]): ``-c`` and the ``model_reasoning_effort`` setting.
        TURN_ARGUMENTS (ClassVar[Tuple[str, ...]]): Empty: Codex has no turn limit, so the base lists it as a lack.
        TEMPLATE_PREFIX (ClassVar[str]): The prefix of the template ids.
        PROJECT_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the project scope holds.
        INSTRUCTIONS_FILE (ClassVar[str]): The instructions file.
        CONFIG_FILE (ClassVar[str]): The configuration file, which holds the permissions.
        HOOKS_FILE (ClassVar[str]): The hooks file.
        AGENTS_FOLDER (ClassVar[str]): The folder of the agents.
        SKILLS_FOLDER (ClassVar[str]): The folder of the skills.
        RULES_FOLDER (ClassVar[str]): The folder of the rules.
        RULES_NAME (ClassVar[str]): The name of the rules file.
        TOOL_FOLDERS (ClassVar[Dict[AiToolScope, Tuple[str, ...]]]): ``.codex`` at the project scope.
        KEY_MANAGED_PATHS (ClassVar[Dict[AiToolScope, Tuple[str, ...]]]): ``.codex/config.toml`` at the
            project scope.
        INSTRUCTION_PATHS (ClassVar[Tuple[str, ...]]): ``AGENTS.md`` and ``.codex``.
        AGENT_TIERS (ClassVar[Dict[str, AgentTier]]): The tier of each agent.
        SKILL_NAMES (ClassVar[Tuple[str, ...]]): The names of the skills.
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
        LACKS (ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]): The commands, the structured output and
            the tool limits.
        output_reader (CodexOutputReader): The reader of the output of a headless run.
        logger (Logger): Logger instance.

    Notes:
        - ``instruction_reader`` gives the ``CodexInstructionReader``, which follows no include.
        - The models of the tiers come from the ``openai`` catalogue, and the reasoning level is passed as
          ``model_reasoning_effort``.
        - Codex has the project scope only and no folder exception: its ``config.toml`` is merged key by key with
          the team's keys.
        - Each harness command is also a skill, at ``.agents/skills/<name>/SKILL.md``.
    """

    ID: ClassVar[str] = "codex"
    DISPLAY_NAME: ClassVar[str] = "Codex"
    EXECUTABLE: ClassVar[str] = "codex"
    CATALOG_PROVIDER: ClassVar[Optional[str]] = "openai"
    REASONING_ARGUMENTS: ClassVar[Tuple[str, ...]] = ("-c", "model_reasoning_effort={value}")
    TURN_ARGUMENTS: ClassVar[Tuple[str, ...]] = ()
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(
        {
            AdapterCapability.INSTRUCTIONS,
            AdapterCapability.AGENTS,
            AdapterCapability.SKILLS,
            AdapterCapability.HOOKS,
            AdapterCapability.PERMISSIONS,
            AdapterCapability.HEADLESS,
            AdapterCapability.TIERS,
            AdapterCapability.REASONING_LEVELS,
        }
    )
    TEMPLATE_PREFIX: ClassVar[str] = "codex"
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
    TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]] = {AiToolScope.PROJECT: (".codex",)}
    KEY_MANAGED_PATHS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]] = {AiToolScope.PROJECT: (CONFIG_FILE,)}
    INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]] = ("AGENTS.md", ".codex")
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
    SKILL_NAMES: ClassVar[Tuple[str, ...]] = ("board", "interview", "release", "rule-add")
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
    LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]] = (
        (
            AdapterCapability.COMMANDS,
            "Skills in .agents/skills/ replace the commands.",
            "Codex has no custom commands, so each one is written as a skill.",
        ),
        (
            AdapterCapability.STRUCTURED_OUTPUT,
            "A JSON object read from the last agent message.",
            "Codex has no structured output, so the result is read from the last agent message.",
        ),
        (
            AdapterCapability.TOOL_LIMITS,
            "The read-only or workspace-write sandbox, with the checks at hand-back and the Git hooks.",
            "Codex cannot limit the tools of one agent, so the sandbox and the checks limit its work.",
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
        self.output_reader = CodexOutputReader()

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
                raise self._unsupported(kind, scope)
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

    def _templates(self) -> List[Tuple[FileKind, str, str, bool]]:
        """List the kind, name, template id and repository-only flag of each file, from ``_entries``.

        Returns:
            List[Tuple[FileKind, str, str, bool]]: The rows, in the order of the specification.
        """
        return [
            (kind, name, template, kind in ScopeSpec.REPOSITORY_ONLY_KINDS)
            for kind, name, template, _ in self._entries()
        ]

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
        arguments = [
            executable,
            self.EXEC_COMMAND,
            self.MODEL_OPTION,
            model,
            self.SANDBOX_OPTION,
            sandbox,
            self.JSON_OPTION,
            *self._reasoning_arguments(request),
            *self._turn_arguments(request),
            self.STDIN_PROMPT,
        ]
        return self._headless(arguments, request, request.prompt)

    ############################
    # Publicly Exposed Methods #
    ############################

    def rule_layout(self) -> Optional[RuleLayout]:
        """Give the layout of the rules of the tool.

        Returns:
            Optional[RuleLayout]: A new ``CodexRuleLayout``.
        """
        return CodexRuleLayout()

    def instruction_reader(self) -> Optional[InstructionReader]:
        """Give the reader of the instruction files of the tool.

        Returns:
            Optional[InstructionReader]: A new ``CodexInstructionReader``.
        """
        return CodexInstructionReader()

    def hook_mapping(self) -> Optional[HookMapping]:
        """Give the mapping between Codex and the hooks.

        Returns:
            Optional[HookMapping]: A new ``CodexHookMapping``.
        """
        return CodexHookMapping()

    def templates(self) -> List[Template]:
        """List the templates of the adapter, in the order of its files, then those of the command skills.

        Returns:
            List[Template]: One template per file, then one per command skill.

        Raises:
            SESkillCatalogInvalid: When the catalogue of the harness commands is invalid.
        """
        folder = self._templates_folder()
        found = [
            Template(id=template, version=self.TEMPLATE_VERSION, path=folder / file)
            for _, _, template, file in self._entries()
        ]
        found.extend(self.command_templates())
        self.logger.debug("Codex holds %d templates.", len(found))
        return found

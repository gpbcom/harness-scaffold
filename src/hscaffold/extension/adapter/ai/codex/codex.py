from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple

# Third-party imports
import tomlkit

# First-party imports
from hscaffold.core.instruction.reader import InstructionReader
from hscaffold.extension.adapter.ai.codex.hook.mapping import CodexHookMapping
from hscaffold.extension.adapter.ai.codex.instruction.reader import CodexInstructionReader
from hscaffold.extension.adapter.ai.codex.output.output import CodexOutputReader
from hscaffold.extension.adapter.ai.codex.rule.layout import CodexRuleLayout
from hscaffold.extension.adapter.ai.hook import HookMapping
from hscaffold.extension.adapter.ai.layout import RuleLayout
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.agent.definition.definition import AgentDefinition
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.extension.adapter.ai.desktop.desktop import DesktopProfile
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.extension.adapter.ai.run.enums import AgentTool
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
        POLICY_TEMPLATE (ClassVar[str]): The id of the template of a skill's policy file.
        POLICY_TEMPLATE_FILE (ClassVar[str]): The template file of a skill's policy.
        POLICY_PATH (ClassVar[str]): The path of a skill's policy file, below the folder of the skill.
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
        LACKS (ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]): The commands, the structured output,
            the tool limits and the rate-limit answer.
        NOTIFY_LINE (ClassVar[str]): The line the person may add to their own ``~/.codex/config.toml``.
        DESKTOP_LACKS (ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]): The notification, the scheduled
            run and the conversation.
        SCHEDULER (ClassVar[str]): The name of the ChatGPT desktop app's scheduled tasks.
        SCHEDULER_STEPS (ClassVar[Tuple[str, ...]]): The steps to schedule a task in the ChatGPT desktop app.
        output_reader (CodexOutputReader): The reader of the output of a headless run.
        logger (Logger): Logger instance.

    Notes:
        - ``instruction_reader`` gives the ``CodexInstructionReader``, which follows no include.
        - The models of the tiers come from the ``openai`` catalogue, and the reasoning level is passed as
          ``model_reasoning_effort``.
        - Codex has the project scope only and no folder exception: its ``config.toml`` is merged key by key with
          the team's keys.
        - The agents and skills come from the neutral packs. Each harness command is also a skill, at
          ``.agents/skills/<name>/SKILL.md``.
        - Codex has no front-matter setting that leaves a skill to the person, so each skill with side effects gets
          a policy file at ``.agents/skills/<name>/agents/openai.yaml``.
        - The desktop capabilities are those the vendor documented on 2026-12-29 (REQ-T05-13): the plugin in
          https://developers.openai.com/plugins/build/plugins.md, MCP in
          https://learn.chatgpt.com/docs/extend/mcp, ``notify`` in
          https://learn.chatgpt.com/docs/config-file/config-advanced, scheduled tasks in
          https://learn.chatgpt.com/docs/automations and conversations in
          https://learn.chatgpt.com/docs/app-server.
        - The person schedules a task once, from a chat: no run is created by file, command line or API, so the
          profile names the scheduler and its steps and still lacks ``scheduled-run``. The steps say only what
          REQ-T13-12 quotes of the vendor's page.
        - **The engine never writes** ``NOTIFY_LINE`` (REQ-T13-04): it is only printed for the person.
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
            AdapterCapability.SKILL_INVOCATION,
            AdapterCapability.PLUGIN_BUNDLE,
            AdapterCapability.MCP_CLIENT,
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
    POLICY_TEMPLATE: ClassVar[str] = "codex-skill-policy"
    POLICY_TEMPLATE_FILE: ClassVar[str] = "policy.yaml"
    POLICY_PATH: ClassVar[str] = "agents/openai.yaml"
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
        (
            AdapterCapability.RATE_LIMIT_ANSWER,
            "A rate-limited run ends as a failed run, and no hold is reported from the tool.",
            "Codex does not tell a rate-limit answer. "
            "A rate-limited run ends as a failed run, and no hold is reported from the tool.",
        ),
    )
    NOTIFY_LINE: ClassVar[str] = 'notify = ["hscaffold", "hook", "notify", "--tool", "codex"]'
    DESKTOP_LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]] = (
        (
            AdapterCapability.NOTIFY,
            "The engine's own sinks of orchestrator.notify, and the line "
            f"{NOTIFY_LINE} that the person may add to their own ~/.codex/config.toml, which the engine never writes.",
            "notify is ignored by {name} in a project's .codex/config.toml. "
            "Replacement: The engine's own sinks of orchestrator.notify, and the line "
            f"{NOTIFY_LINE} that the person may add to their own ~/.codex/config.toml, which the engine never writes.",
        ),
        (
            AdapterCapability.SCHEDULED_RUN,
            "board-schedule, which gives the steps and asks the app's chat after the person's yes.",
            "Creating a scheduled run by file, command line or API is not documented for {name}. "
            "Replacement: board-schedule, which gives the steps and asks the app's chat after the person's yes.",
        ),
        (
            AdapterCapability.CONVERSATION,
            "Every ticket stays reachable by its ID, each report naming the ticket, its pull request and the skill "
            "to call.",
            "A conversation that the app lists is not documented for {name}. "
            "Replacement: Every ticket stays reachable by its ID, each report naming the ticket, its pull request "
            "and the skill to call.",
        ),
    )

    SCHEDULER: ClassVar[str] = "ChatGPT desktop app scheduled tasks"
    SCHEDULER_STEPS: ClassVar[Tuple[str, ...]] = (
        "Ask a ChatGPT or Codex chat to create the scheduled task, or to update it later.",
        "Choose to run it in the project directory of your local project, not in an isolated worktree.",
        "Do not look for it in the Codex command line, which has no Scheduled management interface.",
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

    def desktop_profile(self) -> DesktopProfile:
        """Say what the ChatGPT desktop app offers to Codex, and what it lacks.

        Returns:
            DesktopProfile: The plugin, the MCP file of the project, the scheduler with its steps and the unknown
                about the ``.codex`` folder, with one lack per row of ``DESKTOP_LACKS``.
        """
        self.logger.debug("Codex describes its desktop profile.")
        return DesktopProfile(
            plugin_manifest="plugin.json",
            plugin_marketplace=".claude-plugin/marketplace.json",
            mcp_file=self.CONFIG_FILE,
            mcp_key="mcp_servers",
            unknowns=[
                "Whether the ChatGPT desktop app reads the project's .codex/ folder as the command line does "
                "is not documented."
            ],
            scheduler=self.SCHEDULER,
            scheduler_steps=list(self.SCHEDULER_STEPS),
            lacks=[
                Lack(capability=capability, replacement=replacement, message=message.format(name=self.DISPLAY_NAME))
                for capability, replacement, message in self.DESKTOP_LACKS
            ],
        )

    def files(self, config: HarnessConfig, scope: AiToolScope) -> List[FileSpec]:
        """List the files to generate at one scope, the policy files of the skills before the command files.

        Args:
            config (HarnessConfig): The configuration of the harness.
            scope (AiToolScope): The scope to generate for.

        Returns:
            List[FileSpec]: The files of the base, with one policy file per skill or command skill with side effects
                inserted before the command files, which stay last.

        Raises:
            SEAdapterKindUnsupported: When a file has a kind the scope lacks, or belongs to one repository at
                the global scope.
            SEAdapterScopeUnsupported: When the adapter does not declare the scope.
            SESkillCatalogInvalid: When the catalogue of the harness commands is invalid.
            SEAgentPackSectionInvalid: When the section of the agent pack is invalid.
            SEAgentPackBodyMissing: When a kind of agent has no body file.
            SESkillPackInvalid: When a skill is invalid.
            SESkillPackUnreadable: When the skills cannot be read.
        """
        specs = super().files(config, scope)
        policies = [
            FileSpec(
                kind=FileKind.SKILL,
                path=f"{spec.path.rpartition('/')[0]}/{self.POLICY_PATH}",
                template=self.POLICY_TEMPLATE,
                template_version=self.TEMPLATE_VERSION,
                repository_only=False,
            )
            for spec in specs
            if spec.kind == FileKind.SKILL and self.side_effects(spec)
        ]
        self.logger.debug("Codex lists %d skill policy files.", len(policies))
        head = len(specs) - len(self.command_files(scope))
        return specs[:head] + policies + specs[head:]

    def templates(self) -> List[Template]:
        """List the templates of the adapter: those of its files, of the command skills, the skills and the policy.

        Returns:
            List[Template]: One template per file of its own, per command skill and per skill, then the policy's.

        Raises:
            SESkillCatalogInvalid: When the catalogue of the harness commands is invalid.
            SESkillPackUnreadable: When the skills cannot be read.
            SESkillPackInvalid: When a skill is invalid.
        """
        folder = self._templates_folder()
        found = [
            Template(id=template, version=self.TEMPLATE_VERSION, path=folder / file)
            for _, _, template, file in self._entries()
        ]
        found.extend(self.command_templates())
        found.extend(self.skill_templates())
        found.append(
            Template(id=self.POLICY_TEMPLATE, version=self.TEMPLATE_VERSION, path=folder / self.POLICY_TEMPLATE_FILE)
        )
        self.logger.debug("Codex holds %d templates.", len(found))
        return found

    def render_agent(self, agent: AgentDefinition) -> str:
        """Write the agent file of one kind, in the TOML Codex reads.

        Args:
            agent (AgentDefinition): The agent of the pack.

        Returns:
            str: The name, description, model and developer instructions, the last as a multi-line string.

        Raises:
            SEAdapterTierUnknown: When there is no model for the agent's tier.
        """
        data = {
            "name": agent.kind.value,
            "description": agent.description,
            "model": self.model_for_tier(agent.tier),
            "developer_instructions": tomlkit.string(self.agent_body(agent), multiline=True),
        }
        self.logger.debug("Rendered the %s agent for %s.", agent.kind.value, self.ID)
        return tomlkit.dumps(data)

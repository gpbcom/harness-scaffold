from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, Iterable, List, Optional, Tuple

# First-party imports
from hscaffold.extension.adapter.ai.common.output.output import AgentsMdOutputReader
from hscaffold.extension.adapter.ai.common.rule.layout import AgentsMdRuleLayout
from hscaffold.extension.adapter.ai.layout import RuleLayout
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.exception import SEAdapterHeadlessUnavailable
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec


class AgentsMdAdapter(AiToolAdapter[AgentsMdOutputReader]):
    """The common layer for any AI coding tool with no adapter: it says what to write and where, and writes nothing.

    Attributes:
        ID (ClassVar[str]): ``agents-md``.
        DISPLAY_NAME (ClassVar[str]): ``AGENTS.md and Agent Skills``.
        EXECUTABLE (ClassVar[str]): ``agents-md``, a name no program has, as the layer starts none.
        CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): The instructions and the skills.
        TEMPLATE_PREFIX (ClassVar[str]): The prefix of the template ids.
        GLOBAL_ROOT (ClassVar[Optional[str]]): ``None``: the layer has no global scope.
        PROJECT_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the project scope holds.
        INSTRUCTIONS_FILE (ClassVar[str]): The instructions file.
        SKILLS_FOLDER (ClassVar[str]): The folder of the skills.
        TOOL_FOLDERS (ClassVar[Dict[AiToolScope, Tuple[str, ...]]]): Empty: the layer owns no folder.
        INSTRUCTION_PATHS (ClassVar[Tuple[str, ...]]): ``AGENTS.md``.
        INSTRUCTION_GLOBS (ClassVar[Tuple[Tuple[str, str], ...]]): The skill files.
        FORBIDDEN_ACTIONS (ClassVar[Tuple[str, ...]]): The actions an agent never takes.
        LACKS (ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]): Every capability the layer does not give.
        output_reader (AgentsMdOutputReader): The reader of the output, which refuses every output.
        left_paths (FrozenSet[str]): The paths a full adapter of the project writes, which this layer leaves out.
        logger (Logger): Logger instance.

    Notes:
        - It lists every skill of the neutral skill pack, then one skill per harness command a person runs, each
          at ``.agents/skills/<name>/SKILL.md``.
        - No class of another adapter is imported: the layer is a model of ``CodexAdapter``, never a user of it.
        - The class is not registered in ``pyproject.toml``: the lookup finds it.
    """

    ID: ClassVar[str] = "agents-md"
    DISPLAY_NAME: ClassVar[str] = "AGENTS.md and Agent Skills"
    EXECUTABLE: ClassVar[str] = "agents-md"
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(
        {AdapterCapability.INSTRUCTIONS, AdapterCapability.SKILLS}
    )
    TEMPLATE_PREFIX: ClassVar[str] = "agents-md"
    GLOBAL_ROOT: ClassVar[Optional[str]] = None
    PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]] = (FileKind.INSTRUCTIONS, FileKind.SKILL)
    TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]] = {}
    INSTRUCTIONS_FILE: ClassVar[str] = "AGENTS.md"
    SKILLS_FOLDER: ClassVar[str] = ".agents/skills"
    INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]] = ("AGENTS.md",)
    INSTRUCTION_GLOBS: ClassVar[Tuple[Tuple[str, str], ...]] = ((".agents/skills", "*/SKILL.md"),)
    FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]] = (
        "git-commit",
        "git-merge",
        "git-rebase",
        "git-stash",
        "git-reset",
        "git-push",
    )
    LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]] = (
        (
            AdapterCapability.AGENTS,
            "The session does the work itself, following the skills in .agents/skills/.",
            "The common layer has no agents. "
            "The session does the work itself, following the skills in .agents/skills/.",
        ),
        (
            AdapterCapability.COMMANDS,
            "Skills in .agents/skills/ replace the commands.",
            "The common layer has no commands. Skills in .agents/skills/ replace the commands.",
        ),
        (
            AdapterCapability.HOOKS,
            "AGENTS.md asks the session to run the project's format and check commands before it ends its work.",
            "The common layer has no hooks. "
            "AGENTS.md asks the session to run the project's format and check commands before it ends its work.",
        ),
        (
            AdapterCapability.PERMISSIONS,
            "AGENTS.md lists the actions kept for a person, and the tool's own approval questions stay in force.",
            "The common layer writes no permissions. "
            "AGENTS.md lists the actions kept for a person, and the tool's own approval questions stay in force.",
        ),
        (
            AdapterCapability.HEADLESS,
            "The skills are run from the tool's chat, and a ticket run needs a tool with a full adapter.",
            "The common layer has no headless mode. "
            "The skills are run from the tool's chat, and a ticket run needs a tool with a full adapter.",
        ),
        (
            AdapterCapability.TIERS,
            "The model chosen in the tool is used for every tier.",
            "The common layer has no model tiers. The model chosen in the tool is used for every tier.",
        ),
        (
            AdapterCapability.TOOL_LIMITS,
            "AGENTS.md lists what an agent never does.",
            "The common layer cannot limit the tools of an agent. AGENTS.md lists what an agent never does.",
        ),
        (
            AdapterCapability.STRUCTURED_OUTPUT,
            "No run is started, so no answer is read.",
            "The common layer has no structured output. No run is started, so no answer is read.",
        ),
        (
            AdapterCapability.REASONING_LEVELS,
            "The tool's own default reasoning is used.",
            "The common layer sets no reasoning level. The tool's own default reasoning is used.",
        ),
        (
            AdapterCapability.TURN_LIMIT,
            "No run is started, so there are no turns to limit.",
            "The common layer has no turn limit. No run is started, so there are no turns to limit.",
        ),
        (
            AdapterCapability.SKILL_INVOCATION,
            "The description of a skill says when to use it, and the person starts it by naming it.",
            "The common layer has no setting that leaves a skill for the person to start, "
            "so it may start one with side effects. "
            "The description of a skill says when to use it, and the person starts it by naming it.",
        ),
        (
            AdapterCapability.RATE_LIMIT_ANSWER,
            "No run is started, so no rate-limit answer is met.",
            "The common layer tells no rate-limit answer. No run is started, so no rate-limit answer is met.",
        ),
    )

    def __init__(self, executable: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        """Create the adapter.

        Args:
            executable (Optional[str]): The executable name, ``agents-md`` by default, which the layer never starts.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(executable)
        self.logger = logger if logger else getLogger(__name__)
        self.output_reader = AgentsMdOutputReader()
        self.left_paths: FrozenSet[str] = frozenset()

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
            SEAdapterKindUnsupported: When the layer has no file of that kind.
        """
        match kind:
            case FileKind.INSTRUCTIONS:
                path = self.INSTRUCTIONS_FILE
            case FileKind.SKILL:
                path = f"{self.SKILLS_FOLDER}/{name}/SKILL.md"
            case _:
                raise self._unsupported(kind, scope)
        self.logger.debug("Common layer path of %s %s is %s.", kind.value, name, path)
        return path

    def _templates(self) -> List[Tuple[FileKind, str, str, bool]]:
        """List the kind, name, template id and repository-only flag of the instructions file, the only own one.

        Returns:
            List[Tuple[FileKind, str, str, bool]]: The one row.

        Notes:
            - The skills come from the neutral skill pack, through ``skill_files``.
        """
        kind = FileKind.INSTRUCTIONS
        template = f"{self.TEMPLATE_PREFIX}-instructions"
        self.logger.debug("The common layer's own file is %s.", self.INSTRUCTIONS_FILE)
        return [(kind, self.INSTRUCTIONS_FILE, template, kind in ScopeSpec.REPOSITORY_ONLY_KINDS)]

    def _files(self, config: HarnessConfig, scope: ScopeSpec) -> List[FileSpec]:
        """List the files to generate, without the paths a full adapter writes.

        Args:
            config (HarnessConfig): The configuration of the harness.
            scope (ScopeSpec): The scope to generate for.

        Returns:
            List[FileSpec]: The files of the base, without those of ``left_paths``.
        """
        specs = [spec for spec in super()._files(config, scope) if spec.path not in self.left_paths]
        self.logger.debug("The common layer keeps %d files after %d left paths.", len(specs), len(self.left_paths))
        return specs

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        """Refuse a headless command, as the layer starts no run.

        Args:
            executable (str): The resolved executable, never used.
            request (AgentRequest): The request, never used.
            model (str): The model of the request's tier, never used.

        Returns:
            HeadlessCommand: Nothing, as it always raises.

        Raises:
            SEAdapterHeadlessUnavailable: Always.
        """
        self.logger.error("The common layer has no headless mode.")
        raise SEAdapterHeadlessUnavailable(
            self.ID,
            f"The {self.DISPLAY_NAME} layer starts no run.",
            "Use a tool with a full adapter for a ticket run.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def leave(self, paths: Iterable[str]) -> None:
        """Leave out the paths a full adapter of the project writes.

        Args:
            paths (Iterable[str]): The paths, which replace the ones left before.
        """
        self.left_paths = frozenset(paths)
        self.logger.debug("The common layer leaves %d paths.", len(self.left_paths))

    def rule_layout(self) -> Optional[RuleLayout]:
        """Give the layout of the rules of the tool.

        Returns:
            Optional[RuleLayout]: A new ``AgentsMdRuleLayout``, ``None`` when ``AGENTS.md`` is left.
        """
        if self.INSTRUCTIONS_FILE in self.left_paths:
            self.logger.debug("AGENTS.md is left, so the common layer has no rule layout.")
            return None
        return AgentsMdRuleLayout()

    def skill_files(self, scope: AiToolScope) -> List[FileSpec]:
        """List the files of the pack's skills at one scope, without the paths a full adapter writes.

        Args:
            scope (AiToolScope): The scope to generate for.

        Returns:
            List[FileSpec]: The files of the base, without those of ``left_paths``.

        Raises:
            SEAdapterScopeUnsupported: When the layer does not declare the scope.
            SESkillPackUnreadable: When the skills cannot be read.
            SESkillPackInvalid: When a skill is invalid.
        """
        specs = [spec for spec in super().skill_files(scope) if spec.path not in self.left_paths]
        self.logger.debug("The common layer keeps %d skill files.", len(specs))
        return specs

    def command_files(self, scope: AiToolScope) -> List[FileSpec]:
        """List the files of the command skills at one scope, without the paths a full adapter writes.

        Args:
            scope (AiToolScope): The scope to generate for.

        Returns:
            List[FileSpec]: The files of the base, without those of ``left_paths``.

        Raises:
            SEAdapterScopeUnsupported: When the layer does not declare the scope.
            SESkillCatalogInvalid: When the catalogue of the harness commands is invalid.
        """
        specs = [spec for spec in super().command_files(scope) if spec.path not in self.left_paths]
        self.logger.debug("The common layer keeps %d command files.", len(specs))
        return specs

    def templates(self) -> List[Template]:
        """List the templates of the adapter, in the order of its files, whatever is left.

        Returns:
            List[Template]: The instructions, then the skills of the pack, then those of the command skills.

        Raises:
            SESkillCatalogInvalid: When the catalogue of the harness commands is invalid.
            SESkillPackUnreadable: When the skills cannot be read.
            SESkillPackInvalid: When a skill is invalid.
        """
        instructions = Template(
            id=f"{self.TEMPLATE_PREFIX}-instructions",
            version=self.TEMPLATE_VERSION,
            path=self._templates_folder() / self.INSTRUCTIONS_FILE,
        )
        found = [instructions, *self.skill_templates(), *self.command_templates()]
        self.logger.debug("The common layer holds %d templates.", len(found))
        return found

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Mapping, Optional, Tuple

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.config.app.exception import SEAppConfigSectionMissing, SEAppConfigUnreadable
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentKindCatalogUnreadable
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.catalog.exception import SECatalogError
from hscaffold.model.engine.orchestrator.run.agent.kind.catalog.catalog import AgentKindCatalog
from hscaffold.model.engine.orchestrator.run.agent.kind.catalog.exception import SEInvalidAgentKindCatalogException
from hscaffold.model.engine.orchestrator.run.agent.kind.entry.exception import SEInvalidAgentKindEntryException
from hscaffold.model.engine.orchestrator.run.agent.kind.enums import AgentToolSet
from hscaffold.model.extension.adapter.ai.exception import SEAdapterTierUnknown
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest


class AgentRunRequestBuilder:
    """Turn a task into the request of one agent run.

    Attributes:
        SECTION (ClassVar[str]): The section of app.yaml that holds the entry of every agent kind.
        READ_ONLY_TOOLS (ClassVar[Tuple[AgentTool, ...]]): The tools of a read-only kind.
        EDITING_TOOLS (ClassVar[Tuple[AgentTool, ...]]): The tools of a kind that edits.
        TURN_LIMIT_LINE (ClassVar[str]): The line that ends the instructions of a run with a turn limit.
        TIME_LIMIT_LINE (ClassVar[str]): The line that ends the instructions of a run with a time limit.
        PERSONAL_BRIEF_HEADING (ClassVar[str]): The line that heads a person's own addition to a brief.
        config (AppConfigFile): The configuration file the catalogue is read from.
        logger (Logger): The logger of the class.
        cache (Optional[AgentKindCatalog]): The catalogue, once read and validated.
        briefs (Dict[AgentKind, str]): A person's own addition to the brief of each kind that has one.

    Notes:
        - The tier, tools and timeout of each kind come from the catalogue (BR-F5-10).
    """

    SECTION: ClassVar[str] = "agent-kinds"
    READ_ONLY_TOOLS: ClassVar[Tuple[AgentTool, ...]] = (AgentTool.READ, AgentTool.SEARCH)
    EDITING_TOOLS: ClassVar[Tuple[AgentTool, ...]] = (
        AgentTool.READ,
        AgentTool.SEARCH,
        AgentTool.EDIT,
        AgentTool.WRITE,
        AgentTool.SHELL,
    )
    TURN_LIMIT_LINE: ClassVar[str] = "Turn limit: {max_turns} turns. Give your answer before you reach it."
    TIME_LIMIT_LINE: ClassVar[str] = "Time limit: {timeout_s} seconds. Give your answer before you reach it."
    PERSONAL_BRIEF_HEADING: ClassVar[str] = "Personal additions to this brief:"

    def __init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the builder.

        Args:
            config (Optional[AppConfigFile]): The configuration file, the one shipped with the engine by default.
            logger (Optional[Logger]): The logger to use, a module one by default.
        """
        self.config = config if config else AppConfigFile()
        self.logger = logger if logger else getLogger(__name__)
        self.cache: Optional[AgentKindCatalog] = None
        self.briefs: Dict[AgentKind, str] = {}

    ############################
    # Publicly Exposed Methods #
    ############################

    def kind_catalog(self) -> AgentKindCatalog:
        """Give the catalogue of the agent kinds, reading it on the first call only.

        Returns:
            AgentKindCatalog: The validated catalogue.

        Raises:
            SEAgentKindCatalogUnreadable: If the section cannot be read or is not valid.
        """
        if self.cache is not None:
            self.logger.debug("The catalogue of the agent kinds is already read.")
            return self.cache
        try:
            self.cache = AgentKindCatalog.model_validate(self.config.section(self.SECTION))
        except (
            SEAppConfigUnreadable,
            SEAppConfigSectionMissing,
            SEInvalidAgentKindEntryException,
            SEInvalidAgentKindCatalogException,
            ValidationError,
        ) as error:
            self.logger.error("Cannot read the catalogue of the agent kinds: %s.", type(error).__name__)
            raise SEAgentKindCatalogUnreadable(
                f"Cannot read the {self.SECTION} section of {self.config.path}.",  # noqa: E501
                "Give one valid entry to each agent kind in that section.",
            ) from error
        self.logger.info("Read the catalogue of %d agent kinds.", len(self.cache.kinds.listed()))
        return self.cache

    def tier_for(self, kind: AgentKind) -> AgentTier:
        """Return the tier an agent kind runs on.

        Args:
            kind (AgentKind): The agent kind.

        Returns:
            AgentTier: The tier of the kind.

        Raises:
            SEAgentKindCatalogUnreadable: If the catalogue cannot be read.
        """
        tier = self.kind_catalog().kinds.entry(kind).tier
        self.logger.debug("Kind %s runs on tier %s.", kind.value, tier.value)
        return tier

    def tools_for(self, kind: AgentKind) -> List[AgentTool]:
        """Return the tools an agent kind may use.

        Args:
            kind (AgentKind): The agent kind.

        Returns:
            List[AgentTool]: A new list of the tools of the kind's tool set.

        Raises:
            SEAgentKindCatalogUnreadable: If the catalogue cannot be read.
        """
        tool_set = self.kind_catalog().kinds.entry(kind).tools
        self.logger.debug("Kind %s has the tool set %s.", kind.value, tool_set.value)
        match tool_set:
            case AgentToolSet.NONE:
                return []
            case AgentToolSet.READ_ONLY:
                return list(self.READ_ONLY_TOOLS)
            case AgentToolSet.EDITING:
                return list(self.EDITING_TOOLS)

    def timeout_for(self, kind: AgentKind) -> int:
        """Return the time a run of an agent kind may take.

        Args:
            kind (AgentKind): The agent kind.

        Returns:
            int: The timeout of the kind, in seconds.

        Raises:
            SEAgentKindCatalogUnreadable: If the catalogue cannot be read.
        """
        timeout_s = self.kind_catalog().kinds.entry(kind).timeout_s
        self.logger.debug("Kind %s may run for %d s.", kind.value, timeout_s)
        return timeout_s

    def read_only_kinds(self) -> List[AgentKind]:
        """List the kinds that only read and search.

        Returns:
            List[AgentKind]: The read-only kinds, in the order of the agent kinds.

        Raises:
            SEAgentKindCatalogUnreadable: If the catalogue cannot be read.
        """
        kinds = self.kind_catalog().kinds
        read_only = [kind for kind in AgentKind if kinds.entry(kind).tools == AgentToolSet.READ_ONLY]
        self.logger.debug("%d agent kinds are read-only.", len(read_only))
        return read_only

    def instruction(self, prompt: str, max_turns: Optional[int], timeout_s: Optional[int] = None) -> str:
        """Write the instructions of a run, ending with its turn limit and its time limit when it has them.

        Args:
            prompt (str): The instruction given to the agent.
            max_turns (Optional[int]): The most turns the run may take, or None for no limit.
            timeout_s (Optional[int]): The time the run may take, in seconds, or None for no limit.

        Returns:
            str: The prompt as given without a limit, else the prompt followed by the line of each limit, the
                turn limit first.
        """
        lines: List[str] = []
        if max_turns is not None:
            self.logger.debug("The instructions end with the limit of %s turns.", max_turns)
            lines.append(self.TURN_LIMIT_LINE.format(max_turns=max_turns))
        if timeout_s is not None:
            self.logger.debug("The instructions end with the time limit of %s s.", timeout_s)
            lines.append(self.TIME_LIMIT_LINE.format(timeout_s=timeout_s))
        if not lines:
            self.logger.debug("No turn limit and no time limit, the instructions are the prompt.")
            return prompt
        return prompt.rstrip() + "\n\n" + "\n".join(lines)

    def turn_limit(self, adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]:
        """Look up the turn limit of a tier's model in the provider's catalogue.

        Args:
            adapter (AiToolAdapter): The adapter of the tool that runs the agent.
            tier (AgentTier): The tier asked for.

        Returns:
            Optional[int]: The turn limit, or None when it is not known or cannot be looked up.
        """
        try:
            catalog = adapter.catalog()
            if catalog is None:
                self.logger.debug("No catalogue, so no turn limit for tier %s.", tier.value)
                return None
            model = adapter.model_for_tier(tier)
        except (SECatalogError, SEAdapterTierUnknown) as error:
            self.logger.warning("No turn limit for tier %s: %s.", tier.value, type(error).__name__)
            return None
        for entry in catalog.models:
            if entry.name == model:
                self.logger.debug("Model %s has the turn limit %s.", model, entry.turn_limit)
                return entry.turn_limit
        self.logger.debug("Model %s has no catalogue entry, so no turn limit.", model)
        return None

    def apply_briefs(self, briefs: Mapping[AgentKind, str]) -> None:
        """Replace the personal additions to the briefs with the given ones.

        Args:
            briefs (Mapping[AgentKind, str]): The addition of each kind that has one.

        Notes:
            - Each text is stripped, and a blank one is dropped.
            - **The text of a brief is never logged.**
        """
        self.briefs = {kind: text.strip() for kind, text in briefs.items() if text.strip()}
        self.logger.info("Applied the personal additions to the briefs of %d agent kinds.", len(self.briefs))

    def brief_for(self, kind: AgentKind) -> Optional[str]:
        """Give the personal addition to the brief of an agent kind.

        Args:
            kind (AgentKind): The agent kind.

        Returns:
            Optional[str]: The addition, or None when the kind has none.
        """
        return self.briefs.get(kind)

    def personal(self, prompt: str, kind: AgentKind) -> str:
        """Append the personal addition of an agent kind to its prompt.

        Args:
            prompt (str): The instruction given to the agent.
            kind (AgentKind): The agent kind.

        Returns:
            str: The prompt as given when the kind has no addition, else the prompt, the heading and the addition.
        """
        addition = self.brief_for(kind)
        if addition is None:
            self.logger.debug("Kind %s has no personal addition to its brief.", kind.value)
            return prompt
        self.logger.debug("Kind %s gets its personal addition to the brief.", kind.value)
        return prompt.rstrip() + "\n\n" + self.PERSONAL_BRIEF_HEADING + "\n\n" + addition

    def build(
        self,
        task_id: str,
        kind: AgentKind,
        prompt: str,
        worktree: str,
        timeout_s: int,
        max_turns: Optional[int] = None,
    ) -> AgentRequest:
        """Build the request of one agent run.

        Args:
            task_id (str): The identifier of the task.
            kind (AgentKind): The agent kind.
            prompt (str): The instruction given to the agent.
            worktree (str): The folder the agent works in.
            timeout_s (int): The time the run may take, in seconds.
            max_turns (Optional[int]): The most turns the run may take, or None for no limit.

        Returns:
            AgentRequest: The request for the kind's tier and tools.

        Notes:
            - The personal addition of the kind comes before the limit lines.
            - A blank prompt gets no addition and no limit line, so that the request still refuses it.
        """
        request = AgentRequest(
            task_id=task_id,
            tier=self.tier_for(kind),
            prompt=self.instruction(self.personal(prompt, kind), max_turns, timeout_s) if prompt.strip() else prompt,
            tools=self.tools_for(kind),
            worktree=worktree,
            timeout_s=timeout_s,
            max_turns=max_turns,
        )
        self.logger.info("Built the request of task %s, kind %s, tier %s.", task_id, kind.value, request.tier.value)
        return request

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentRunError
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.run.enums import AgentStatus, AgentTier
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.module.setup.interview.panel.ask.ask import PanelAsk
from hscaffold.model.module.setup.interview.panel.brief.brief import PanelBriefs
from hscaffold.model.module.setup.interview.panel.proposal.proposal import PanelProposal
from hscaffold.module.setup.interview.facilitation.agent.agent import ProposalAgent
from hscaffold.module.setup.interview.facilitation.exception import SEFacilitationAgentFailed


class HeadlessProposalAgent(ProposalAgent):
    """The proposal agent that runs one agent per ask through the AI coding tool adapter's headless mode.

    Attributes:
        BRIEFS_SECTION (ClassVar[str]): The section of ``app.yaml`` that holds the briefs.
        PROPOSALS_KEY (ClassVar[str]): The key of the structured result that holds the proposals.
        TASK_ID (ClassVar[str]): The template of the task id of a run.
        TIER (ClassVar[AgentTier]): The tier of the agents.
        TIMEOUT_S (ClassVar[int]): The time one agent may take, in seconds.
        PROMPT (ClassVar[str]): The template of the prompt.
        adapter (AiToolAdapter): The adapter of the tool that runs the agents.
        project_root (Path): The folder the agents work in.
        briefs (PanelBriefs): The brief of each role and of each technique.
        logger (Logger): The logger of the class.

    Notes:
        - The agent may not read, edit, write or run anything: its request holds no tool (REQ-T06-02).
        - **Neither the prompt, the record text nor the output is ever logged.**
    """

    BRIEFS_SECTION: ClassVar[str] = "interview-briefs"
    PROPOSALS_KEY: ClassVar[str] = "proposals"
    TASK_ID: ClassVar[str] = "interview-{author}"
    TIER: ClassVar[AgentTier] = AgentTier.MID
    TIMEOUT_S: ClassVar[int] = 600
    PROMPT: ClassVar[str] = (
        "{brief}\n\n"
        "You propose questions for the person, and you never answer for the person.\n"
        "Read the record below, and propose questions on the topic {topic_id}.\n"
        "Answer with one JSON object and nothing else, shaped as "
        '{{"proposals": [{{"question": str, "reason": str, '
        '"options": [{{"id": str, "label": str, "recommended": bool}}]}}]}}.\n'
        "Give each question 2 to 4 options, with the recommended one first.\n"
        "Answer with an empty list when you have nothing to propose.\n\n"
        "Record:\n{record_text}\n"
    )

    def __init__(
        self,
        adapter: AiToolAdapter,
        project_root: Path,
        briefs: Optional[PanelBriefs] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the agent.

        Args:
            adapter (AiToolAdapter): The adapter of the tool that runs the agents.
            project_root (Path): The folder the agents work in.
            briefs (Optional[PanelBriefs]): The briefs, or ``None`` for those of ``app.yaml``.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.adapter = adapter
        self.project_root = project_root
        self.briefs = (
            briefs if briefs is not None else PanelBriefs.model_validate(AppConfigFile().section(self.BRIEFS_SECTION))
        )
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _failed(self, ask: PanelAsk, cause: str) -> SEFacilitationAgentFailed:
        """Build the exception of a failure.

        Args:
            ask (PanelAsk): The ask that failed.
            cause (str): The sentence that says what went wrong, with no record text.

        Returns:
            SEFacilitationAgentFailed: The exception to raise.
        """
        self.logger.debug("The agent of topic %s failed.", ask.topic_id)
        return SEFacilitationAgentFailed(cause, "Check the AI coding tool, then ask again.")

    def _items(self, ask: PanelAsk, result: Optional[Dict[str, JsonValue]]) -> List[JsonValue]:
        """Read the list of proposals of a structured result.

        Args:
            ask (PanelAsk): The ask that was run.
            result (Optional[Dict[str, JsonValue]]): The structured result, if any.

        Returns:
            List[JsonValue]: The items of the list.

        Raises:
            SEFacilitationAgentFailed: If there is no result or no list of proposals.
        """
        items = result.get(self.PROPOSALS_KEY) if result is not None else None
        self.logger.debug("Reading the proposals of topic %s.", ask.topic_id)
        if not isinstance(items, list):
            self.logger.error("The agent of topic %s gave no list of proposals.", ask.topic_id)
            raise self._failed(ask, "The agent gave no list of proposals.")
        return items

    ############################
    # Publicly Exposed Methods #
    ############################

    def request(self, ask: PanelAsk) -> AgentRequest:
        """Build the request of the agent of one ask.

        Args:
            ask (PanelAsk): The ask.

        Returns:
            AgentRequest: The request, with no tool.

        Raises:
            SEFacilitationAgentFailed: If the ask has no author.
        """
        if ask.role is not None:
            author, brief = ask.role.value, self.briefs.roles[ask.role]
        elif ask.technique is not None:
            author, brief = ask.technique.value, self.briefs.techniques[ask.technique]
        else:
            self.logger.error("The ask of topic %s has no author.", ask.topic_id)
            raise self._failed(ask, "The ask has no author.")
        self.logger.debug("Building the request of %s.", author)
        return AgentRequest(
            task_id=self.TASK_ID.format(author=author),
            tier=self.TIER,
            prompt=self.PROMPT.format(brief=brief, topic_id=ask.topic_id, record_text=ask.record_text),
            tools=[],
            worktree=str(self.project_root),
            timeout_s=self.TIMEOUT_S,
        )

    async def propose(self, ask: PanelAsk) -> List[PanelProposal]:
        """Run one agent and read its proposals.

        Args:
            ask (PanelAsk): The ask, holding its author, the topic and the record text.

        Returns:
            List[PanelProposal]: The proposals of the ask's author, in order, possibly none.

        Raises:
            SEFacilitationAgentFailed: If the run fails or its answer holds no valid proposals.
        """
        run = AgentRunFactory(self.adapter, self.request(ask)).create()
        try:
            await run.execute()
        except SEAgentRunError as error:
            self.logger.error("The run of topic %s failed: %s.", ask.topic_id, type(error).__name__)
            raise self._failed(ask, f"The run failed with {type(error).__name__}.") from error
        result = run.result
        if result is None or result.status != AgentStatus.DONE:
            self.logger.error("The run of topic %s did not end done.", ask.topic_id)
            raise self._failed(ask, "The run did not end done.")
        proposals: List[PanelProposal] = []
        for item in self._items(ask, result.output.result):
            if not isinstance(item, dict):
                self.logger.error("A proposal of topic %s is not an object.", ask.topic_id)
                raise self._failed(ask, "A proposal is not an object.")
            try:
                proposals.append(
                    PanelProposal.model_validate(
                        {
                            "role": ask.role,
                            "technique": ask.technique,
                            "topic_id": ask.topic_id,
                            "question": item.get("question"),
                            "reason": item.get("reason"),
                            "options": item.get("options"),
                        }
                    )
                )
            except SEInvalidModelException as error:
                self.logger.error("A proposal of topic %s is invalid: %s.", ask.topic_id, type(error).__name__)
                raise self._failed(ask, f"A proposal is invalid: {type(error).__name__}.") from error
        self.logger.info("The agent proposed %d questions on topic %s.", len(proposals), ask.topic_id)
        return proposals

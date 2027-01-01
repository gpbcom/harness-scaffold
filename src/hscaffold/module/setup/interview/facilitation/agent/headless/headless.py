from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.call.guard.coroutine.guard import AsyncCallGuard
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.engine.orchestrator.routing.exception import SERoutingError
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.call.factory.factory import OneShotAgentFactory
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentKindError, SEAgentRunError
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEScratchError
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.setup.interview.panel.answer.answer import PanelAnswer
from hscaffold.model.module.setup.interview.panel.ask.ask import PanelAsk
from hscaffold.model.module.setup.interview.panel.brief.brief import PanelBriefs
from hscaffold.model.module.setup.interview.panel.proposal.proposal import PanelProposal
from hscaffold.module.setup.interview.facilitation.agent.agent import ProposalAgent
from hscaffold.module.setup.interview.facilitation.exception import SEFacilitationAgentFailed


class HeadlessProposalAgent(ProposalAgent):
    """The proposal agent that asks an interviewer for each author through the one-off call.

    Attributes:
        BRIEFS_SECTION (ClassVar[str]): The section of ``app.yaml`` that holds the briefs.
        TASK_ID (ClassVar[str]): The template of the task id of a call.
        KIND (ClassVar[AgentKind]): The kind of agent asked.
        ACTION (ClassVar[str]): The action of the error of a failed call.
        PROMPT (ClassVar[str]): The template of the prompt.
        project_root (Path): The project root.
        config (HarnessConfig): The validated ``harness.yaml``.
        briefs (PanelBriefs): The brief of each role and of each technique.
        routing (AgentRouting): The routing of the call.
        journal (Optional[CallJournal]): The journal of the call, ``None`` for the call's own.
        logger (Logger): The logger of the class.

    Notes:
        - The agent gets no tool and works in an empty throwaway folder that the call makes (REQ-T06-23).
        - It proposes, and never answers for the person (BR-F11-03).
        - **Neither the prompt, the record text nor the answer is ever logged.**
    """

    BRIEFS_SECTION: ClassVar[str] = "interview-briefs"
    TASK_ID: ClassVar[str] = "interview-{author}"
    KIND: ClassVar[AgentKind] = AgentKind.INTERVIEWER
    ACTION: ClassVar[str] = "Check the AI coding tool, then ask again."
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
        project_root: Path,
        config: HarnessConfig,
        briefs: Optional[PanelBriefs] = None,
        routing: Optional[AgentRouting] = None,
        journal: Optional[CallJournal] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the agent.

        Args:
            project_root (Path): The project root.
            config (HarnessConfig): The validated ``harness.yaml``.
            briefs (Optional[PanelBriefs]): The briefs, or ``None`` for those of ``app.yaml``.
            routing (Optional[AgentRouting]): The routing, built from the configuration when ``None``.
            journal (Optional[CallJournal]): The journal of the call, or ``None`` for the call's own.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.project_root = project_root
        self.config = config
        self.briefs = (
            briefs if briefs is not None else PanelBriefs.model_validate(AppConfigFile().section(self.BRIEFS_SECTION))
        )
        self.routing = routing if routing else AgentRouting(config)
        self.journal = journal
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _author(self, ask: PanelAsk) -> Tuple[str, str]:
        """Find the author of an ask and its brief: the role's, else the technique's.

        Args:
            ask (PanelAsk): The ask.

        Returns:
            Tuple[str, str]: The value of the role or technique, and its brief.

        Raises:
            SEFacilitationAgentFailed: If the ask has no author.
        """
        if ask.role is not None:
            author, brief = ask.role.value, self.briefs.roles.brief_for_role(ask.role)
        elif ask.technique is not None:
            author, brief = ask.technique.value, self.briefs.techniques.brief_for_technique(ask.technique)
        else:
            self.logger.error("The ask of topic %s has no author.", ask.topic_id)
            raise SEFacilitationAgentFailed("The ask has no author.", self.ACTION)
        self.logger.debug("The author of the ask is %s.", author)
        return author, brief

    def _proposals(self, ask: PanelAsk, answer: PanelAnswer) -> List[PanelProposal]:
        """Turn each question of an answer into a proposal of the ask's author and topic.

        Args:
            ask (PanelAsk): The ask.
            answer (PanelAnswer): The typed answer.

        Returns:
            List[PanelProposal]: The proposals, in the order of the questions.

        Raises:
            SEFacilitationAgentFailed: If a question makes no valid proposal.
        """
        proposals: List[PanelProposal] = []
        for question in answer.proposals:
            try:
                proposals.append(
                    PanelProposal.model_validate(
                        {
                            "role": ask.role,
                            "technique": ask.technique,
                            "topic_id": ask.topic_id,
                            "question": question.question,
                            "reason": question.reason,
                            "options": question.options,
                        }
                    )
                )
            except SEInvalidModelException as error:
                self.logger.error("A proposal of topic %s is invalid: %s.", ask.topic_id, type(error).__name__)
                raise SEFacilitationAgentFailed(
                    f"A proposal is invalid: {type(error).__name__}.", self.ACTION
                ) from error
        self.logger.debug("Read %d proposals of topic %s.", len(proposals), ask.topic_id)
        return proposals

    async def _ask(self, ask: PanelAsk) -> PanelAnswer:
        """Make the one-off call of the interviewer.

        Args:
            ask (PanelAsk): The ask.

        Returns:
            PanelAnswer: The validated answer.

        Raises:
            SEFacilitationAgentFailed: If the ask has no author or the call ends with no answer.
        """
        author, _ = self._author(ask)
        call = OneShotAgentFactory(
            self.KIND,
            self.TASK_ID.format(author=author),
            self.brief(ask),
            PanelAnswer,
            self.config,
            self.project_root,
            folder=None,
            routing=self.routing,
            journal=self.journal,
        ).create()
        self.logger.debug("Asking the interviewer of topic %s.", ask.topic_id)
        await call.execute()
        if call.answer is None:
            self.logger.error("The call of topic %s ended with no answer.", ask.topic_id)
            raise SEFacilitationAgentFailed("The agent gave no answer.", self.ACTION)
        self.logger.info("The interviewer answered on topic %s.", ask.topic_id)
        return call.answer

    ############################
    # Publicly Exposed Methods #
    ############################

    def brief(self, ask: PanelAsk) -> str:
        """Build the brief of the agent of one ask.

        Args:
            ask (PanelAsk): The ask.

        Returns:
            str: The prompt filled with the author's brief, the topic and the record text.

        Raises:
            SEFacilitationAgentFailed: If the ask has no author.
        """
        _, brief = self._author(ask)
        self.logger.debug("Building the brief of topic %s.", ask.topic_id)
        return self.PROMPT.format(brief=brief, topic_id=ask.topic_id, record_text=ask.record_text)

    async def propose(self, ask: PanelAsk) -> List[PanelProposal]:
        """Ask one interviewer for its proposals.

        Args:
            ask (PanelAsk): The ask, holding its author, the topic and the record text.

        Returns:
            List[PanelProposal]: The proposals of the ask's author, in order, possibly none.

        Raises:
            SEFacilitationAgentFailed: If the call fails or its answer holds no valid proposals.
        """
        guard = AsyncCallGuard(
            SEFacilitationAgentFailed,
            action=self.ACTION,
            mapped=(SEAgentRunError, SEAgentKindError, SERoutingError, SEScratchError),
        )
        self.logger.debug("Guarding the call of topic %s.", ask.topic_id)
        proposals = self._proposals(ask, await guard(self._ask)(ask))
        self.logger.info("The agent proposed %d questions on topic %s.", len(proposals), ask.topic_id)
        return proposals

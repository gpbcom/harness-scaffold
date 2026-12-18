from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.setup.interview.panel.ask.ask import PanelAsk
from hscaffold.model.module.setup.interview.panel.enums import FacilitationTechnique, PanelRole
from hscaffold.model.module.setup.interview.panel.proposal.proposal import PanelProposal
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.module.setup.interview.facilitation.agent.agent import ProposalAgent
from hscaffold.module.setup.interview.facilitation.choice.choice import ProposalChoice
from hscaffold.module.setup.interview.facilitation.exception import (
    SEFacilitationAgentFailed,
    SEFacilitationTopicUnknown,
)
from hscaffold.module.setup.interview.facilitation.panel.panel import InterviewPanel
from hscaffold.module.setup.interview.record.record import InterviewRecordFile


class InterviewFacilitation:
    """The opt-in facilitation of one topic of the interview (UC-F11-08).

    Attributes:
        OFFER (ClassVar[str]): The offer shown to the person.
        FAILED (ClassVar[str]): The line written when the facilitation fails.
        enabled (bool): Whether the person turned the facilitation on.
        choice (ProposalChoice): The choice of the proposals.
        agent (Optional[ProposalAgent]): The agent, or ``None`` when no AI coding tool is set up.
        console (TerminalConsole): The console that writes.
        record_file (InterviewRecordFile): The file class that builds the record's text.
        logger (Logger): The logger of the facilitation.

    Notes:
        - It is off by default, and then the interview is today's (D47).
        - **It never writes a file**: the caller writes the record returned, so a failure changes no file.
        - **No record text is ever logged.**
    """

    OFFER: ClassVar[str] = "Facilitate this topic"
    FAILED: ClassVar[str] = "The facilitation could not run: {cause} The interview goes on without it."

    def __init__(
        self,
        enabled: bool,
        choice: ProposalChoice,
        agent: Optional[ProposalAgent] = None,
        console: Optional[TerminalConsole] = None,
        record_file: Optional[InterviewRecordFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the facilitation.

        Args:
            enabled (bool): Whether the facilitation is turned on.
            choice (ProposalChoice): The choice that shows the proposals.
            agent (Optional[ProposalAgent]): The agent, or ``None`` when no AI coding tool is set up.
            console (Optional[TerminalConsole]): The console, or ``None`` for a new one.
            record_file (Optional[InterviewRecordFile]): The record file, or ``None`` for a new one.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.enabled = enabled
        self.choice = choice
        self.agent = agent
        self.console = console if console else TerminalConsole()
        self.record_file = record_file if record_file else InterviewRecordFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _check_topic(self, record: InterviewRecord, topic_id: str) -> None:
        """Refuse a topic the record lacks.

        Args:
            record (InterviewRecord): The record given.
            topic_id (str): The topic asked for.

        Raises:
            SEFacilitationTopicUnknown: If the record lacks the topic.
        """
        if record.topic(topic_id) is None:
            self.logger.error("The record has no topic %s.", topic_id)
            raise SEFacilitationTopicUnknown(
                f"Invalid topic: {topic_id!r}.",
                "Must be a topic of the record.",
            )

    def _degrade(self, record: InterviewRecord, error: SEFacilitationAgentFailed) -> InterviewRecord:
        """Tell the person the facilitation failed and give the record back unchanged.

        Args:
            record (InterviewRecord): The record given.
            error (SEFacilitationAgentFailed): The failure of the agent.

        Returns:
            InterviewRecord: The record given, unchanged.
        """
        self.console.write(self.FAILED.format(cause=error.cause))
        self.logger.warning("The facilitation failed, the interview goes on without it.")
        return record

    ############################
    # Publicly Exposed Methods #
    ############################

    def offered(self) -> bool:
        """Tell whether the facilitation is offered.

        Returns:
            bool: ``True`` only when it is enabled and an agent is set.
        """
        offered = self.enabled and self.agent is not None
        if self.enabled and self.agent is None:
            self.logger.warning("The facilitation is on but no AI coding tool is set up.")
        self.logger.debug("The facilitation is offered: %s.", offered)
        return offered

    async def facilitate(
        self,
        record: InterviewRecord,
        topic_id: str,
        person: str,
        roles: Optional[Sequence[PanelRole]] = None,
    ) -> InterviewRecord:
        """Facilitate one topic with the panel and record what the person chooses.

        Args:
            record (InterviewRecord): The record given.
            topic_id (str): The topic to facilitate.
            person (str): The person who chooses.
            roles (Optional[Sequence[PanelRole]]): The roles to ask, or ``None`` for the five roles.

        Returns:
            InterviewRecord: The record given when not offered or on failure, else the record with the choices.

        Raises:
            SEFacilitationTopicUnknown: If the record lacks the topic.
        """
        if self.agent is None or not self.offered():
            return record
        self._check_topic(record, topic_id)
        try:
            proposals: List[PanelProposal] = await InterviewPanel(self.agent).read(
                self.record_file.to_text(record), topic_id, roles
            )
        except SEFacilitationAgentFailed as error:
            return self._degrade(record, error)
        self.logger.info("Facilitated the topic %s.", topic_id)
        return self.choice.choose(record, proposals, person)

    async def run_technique(
        self,
        record: InterviewRecord,
        topic_id: str,
        technique: FacilitationTechnique,
        person: str,
    ) -> InterviewRecord:
        """Facilitate one topic with one technique and record what the person chooses.

        Args:
            record (InterviewRecord): The record given.
            topic_id (str): The topic to facilitate.
            technique (FacilitationTechnique): The technique to run.
            person (str): The person who chooses.

        Returns:
            InterviewRecord: The record given when not offered or on failure, else the record with the choices.

        Raises:
            SEFacilitationTopicUnknown: If the record lacks the topic.
        """
        if self.agent is None or not self.offered():
            return record
        self._check_topic(record, topic_id)
        ask = PanelAsk(technique=technique, topic_id=topic_id, record_text=self.record_file.to_text(record))
        try:
            proposals: List[PanelProposal] = await self.agent.propose(ask)
        except SEFacilitationAgentFailed as error:
            return self._degrade(record, error)
        self.logger.info("Ran the technique %s on the topic %s.", technique.value, topic_id)
        return self.choice.choose(record, proposals, person)

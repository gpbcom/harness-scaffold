from __future__ import annotations

# Standard library imports
from datetime import date
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.setup.interview.panel.proposal.proposal import PanelProposal
from hscaffold.model.module.setup.interview.question.question import InterviewQuestion
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.module.setup.interview.answer.recorder import AnswerRecorder
from hscaffold.module.setup.interview.facilitation.exception import SEFacilitationTopicUnknown
from hscaffold.module.setup.interview.question.screen import QuestionScreen


class ProposalChoice:
    """Shows the proposals one at a time and records only what the person chooses.

    Attributes:
        FREE (ClassVar[str]): The reply that asks to type an own answer, ``0``.
        REJECT (ClassVar[str]): The reply that drops the proposal, ``reject``.
        STOP (ClassVar[str]): The reply that ends the choosing, ``stop``.
        MADE_BY (ClassVar[str]): The line that says who proposed and why.
        ACTIONS (ClassVar[str]): The prompt that lists the replies.
        TYPE_ANSWER (ClassVar[str]): The prompt of a typed answer.
        today (date): The date given to every answer.
        console (TerminalConsole): The console that writes and reads.
        recorder (AnswerRecorder): The recorder of the chosen answers.
        screen (QuestionScreen): The screen that shows each question.
        logger (Logger): The logger of the choice.

    Notes:
        - **A proposal stays a proposal until the person chooses it** (BR-F11-03): none is recorded unchosen.
        - **No answer's text is ever logged.**
    """

    FREE: ClassVar[str] = "0"
    REJECT: ClassVar[str] = "reject"
    STOP: ClassVar[str] = "stop"
    MADE_BY: ClassVar[str] = "Proposed by {author}: {reason}"
    ACTIONS: ClassVar[str] = (
        'Type a number to keep that option, 0 to type your own answer, "reject" to drop the proposal or "stop" to end.'
    )
    TYPE_ANSWER: ClassVar[str] = "Type your answer."

    def __init__(
        self,
        today: date,
        console: Optional[TerminalConsole] = None,
        recorder: Optional[AnswerRecorder] = None,
        screen: Optional[QuestionScreen] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the choice.

        Args:
            today (date): The date given to every answer.
            console (Optional[TerminalConsole]): The console, or ``None`` for a new one.
            recorder (Optional[AnswerRecorder]): The recorder, or ``None`` for a new one.
            screen (Optional[QuestionScreen]): The screen, or ``None`` for one on the console.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.today = today
        self.console = console if console else TerminalConsole()
        self.recorder = recorder if recorder else AnswerRecorder()
        self.screen = screen if screen else QuestionScreen(self.console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _next_number(self, answer_ids: Sequence[str]) -> int:
        """Give the number after the highest one of a topic's answer ids.

        Args:
            answer_ids (Sequence[str]): The ids of the answers of the topic.

        Returns:
            int: One more than the highest number, or 1 when there is none.
        """
        highest = 0
        for answer_id in answer_ids:
            suffix = answer_id.rsplit(".", 1)[-1]
            if suffix.isdigit():
                highest = max(highest, int(suffix))
        self.logger.debug("The highest answer number is %d.", highest)
        return highest + 1

    def _ask(self, record: InterviewRecord, question: InterviewQuestion, person: str) -> Optional[InterviewRecord]:
        """Ask what to do with one proposal until the reply is understood.

        Args:
            record (InterviewRecord): The record given.
            question (InterviewQuestion): The question of the proposal.
            person (str): The person who chooses.

        Returns:
            Optional[InterviewRecord]: The record with the answer, the record unchanged when the proposal is
                dropped, or ``None`` when the person stops.
        """
        while True:
            reply = self.console.read(self.ACTIONS)
            if reply is None:
                self.logger.debug("The input ended.")
                return None
            action = reply.strip().casefold()
            if action == self.STOP:
                self.logger.debug("The person stopped.")
                return None
            if action == self.REJECT:
                self.logger.info("Dropped the proposal %s.", question.id)
                return record
            if action == self.FREE:
                text = self.console.read(self.TYPE_ANSWER)
                if text is None or not text.strip():
                    self.logger.info("Dropped the proposal %s, no answer typed.", question.id)
                    return record
                return self.recorder.type_answer(record, question, text, person, self.today)
            if action.isdigit() and 1 <= int(action) <= len(question.options):
                option = question.options[int(action) - 1]
                return self.recorder.choose(record, question, option.id, person, self.today)
            self.logger.debug("The reply was not understood.")

    ############################
    # Publicly Exposed Methods #
    ############################

    def question(self, record: InterviewRecord, proposal: PanelProposal) -> InterviewQuestion:
        """Build the question of a proposal.

        Args:
            record (InterviewRecord): The record given.
            proposal (PanelProposal): The proposal to show.

        Returns:
            InterviewQuestion: The question, its options in their order, each from the proposal's author.

        Raises:
            SEFacilitationTopicUnknown: If the record lacks the topic of the proposal.
        """
        topic = record.topic(proposal.topic_id)
        if topic is None:
            self.logger.error("The record has no topic %s.", proposal.topic_id)
            raise SEFacilitationTopicUnknown(
                f"Invalid topic: {proposal.topic_id!r}.",
                "Must be a topic of the record.",
            )
        same_part: List[str] = [item.id for item in record.topics if item.part == topic.part]
        number = self._next_number([answer.id for answer in topic.answers])
        options = [option.model_copy(update={"proposed_from": proposal.made_by}) for option in proposal.options]
        self.logger.debug("Built the question %s.%d.", topic.id, number)
        return InterviewQuestion(
            id=f"{topic.id}.{number}",
            topic_id=topic.id,
            topic_title=topic.title,
            part=topic.part,
            position=same_part.index(topic.id) + 1,
            total=len(same_part),
            text=proposal.question,
            options=options,
            harness_key=None,
        )

    def choose(self, record: InterviewRecord, proposals: Sequence[PanelProposal], person: str) -> InterviewRecord:
        """Show the proposals one at a time and record only what the person chooses.

        Args:
            record (InterviewRecord): The record given.
            proposals (Sequence[PanelProposal]): The proposals to show, in order.
            person (str): The person who chooses.

        Returns:
            InterviewRecord: A new record, holding only the options kept and the answers typed.

        Raises:
            SEFacilitationTopicUnknown: If the record lacks the topic of a proposal.
        """
        current = record
        for proposal in proposals:
            question = self.question(current, proposal)
            self.screen.display(question)
            self.console.write(self.MADE_BY.format(author=proposal.made_by, reason=proposal.reason))
            result = self._ask(current, question, person)
            if result is None:
                self.logger.info("Stopped before the end of the proposals.")
                break
            current = result
        return current

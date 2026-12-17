from __future__ import annotations

# Standard library imports
from datetime import date
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.model.module.setup.interview.answer.answer import InterviewAnswer
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.question.question import InterviewQuestion
from hscaffold.model.module.setup.interview.record.enums import RecordStatus
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.enums import TopicState
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic
from hscaffold.module.setup.interview.exception import (
    SEInterviewOptionUnknown,
    SEInterviewReasonMissing,
    SEInterviewTopicUnknown,
)


class AnswerRecorder:
    """Turns each choice of the person into an answer of the interview record.

    Attributes:
        FREE_OPTION (ClassVar[str]): The option id of a typed answer, ``free``.
        logger (Logger): The logger of the recorder.

    Notes:
        - **A proposal stays a proposal until the person chooses it** (BR-F11-03).
        - Records are frozen: each method returns a new record and never changes the one given.
        - **No answer's text is ever logged.**
    """

    FREE_OPTION: ClassVar[str] = "free"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the recorder.

        Args:
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _require_topic(self, record: InterviewRecord, question: InterviewQuestion) -> InterviewTopic:
        """Find the topic of a question in the record.

        Args:
            record (InterviewRecord): The record to search.
            question (InterviewQuestion): The question asked.

        Returns:
            InterviewTopic: The topic of the question.

        Raises:
            SEInterviewTopicUnknown: If the record lacks the topic.
        """
        topic = record.topic(question.topic_id)
        if topic is None:
            self.logger.error("The record has no topic %s.", question.topic_id)
            raise SEInterviewTopicUnknown(
                f"Invalid topic: {question.topic_id!r}.",
                "Must be a topic of the record.",
            )
        return topic

    def _require_reason(self, reason: str, question: InterviewQuestion) -> str:
        """Check that a reason is not blank.

        Args:
            reason (str): The reason given.
            question (InterviewQuestion): The question asked.

        Returns:
            str: The reason, stripped.

        Raises:
            SEInterviewReasonMissing: If the reason is blank.
        """
        text = reason.strip()
        if not text:
            self.logger.error("No reason was given for the question %s.", question.id)
            raise SEInterviewReasonMissing(
                f"Invalid reason: {reason!r}.",
                "Must say why the topic is left open or not applicable.",
            )
        return text

    def _store(self, topic: InterviewTopic, record: InterviewRecord, answer: InterviewAnswer) -> InterviewRecord:
        """Put an answer in its topic and return the new record.

        Args:
            topic (InterviewTopic): The topic of the answer, as the record holds it.
            record (InterviewRecord): The record given.
            answer (InterviewAnswer): The answer to store.

        Returns:
            InterviewRecord: A new record.
        """
        answers: List[InterviewAnswer] = []
        replaced = False
        for item in topic.answers:
            if item.id == answer.id:
                answers.append(answer)
                replaced = True
            else:
                answers.append(item)
        if not replaced:
            answers.append(answer)
        state = topic.state
        reason = topic.reason
        match answer.state:
            case AnswerState.ANSWERED:
                state = TopicState.ANSWERED
                reason = None
            case AnswerState.PROPOSED:
                if state == TopicState.PENDING:
                    state = TopicState.IN_PROGRESS
            case AnswerState.OPEN:
                state = TopicState.OPEN
                reason = answer.reason
            case AnswerState.NOT_APPLICABLE:
                state = TopicState.NOT_APPLICABLE
                reason = answer.reason
        self.logger.debug("Topic %s is now %s.", topic.id, state.value)
        new_topic = InterviewTopic(
            id=topic.id, title=topic.title, part=topic.part, state=state, reason=reason, answers=answers
        )
        topics = [new_topic if item.id == topic.id else item for item in record.topics]
        return record.model_copy(update={"topics": topics})

    def _record(
        self,
        record: InterviewRecord,
        question: InterviewQuestion,
        state: AnswerState,
        on: date,
        answer: Optional[str] = None,
        option: Optional[str] = None,
        given_by: Optional[str] = None,
        proposed_by: Optional[str] = None,
        source: Optional[str] = None,
        reason: Optional[str] = None,
    ) -> InterviewRecord:
        """Build the answer of a question and store it.

        Args:
            record (InterviewRecord): The record given.
            question (InterviewQuestion): The question answered.
            state (AnswerState): The state of the answer.
            on (date): The date of the answer.
            answer (Optional[str]): The answer's text.
            option (Optional[str]): The option id.
            given_by (Optional[str]): The person who answered.
            proposed_by (Optional[str]): Who proposed the answer.
            source (Optional[str]): The source of the proposal.
            reason (Optional[str]): The reason of an open or not-applicable answer.

        Returns:
            InterviewRecord: A new record.
        """
        topic = self._require_topic(record, question)
        item = InterviewAnswer(
            id=question.id,
            question=question.text,
            answer=answer,
            option=option,
            state=state,
            given_by=given_by,
            proposed_by=proposed_by,
            source=source,
            on=on,
            harness_key=question.harness_key,
            reason=reason,
        )
        result = self._store(topic, record, item)
        self.logger.info("Recorded the %s answer %s.", state.value, question.id)
        return result

    ############################
    # Publicly Exposed Methods #
    ############################

    def begin(
        self,
        project_name: str,
        catalogue_version: str,
        ai_tool: str,
        started: date,
        topics: Sequence[InterviewTopic],
    ) -> InterviewRecord:
        """Start a draft record with every topic pending.

        Args:
            project_name (str): The name of the project.
            catalogue_version (str): The version of the catalogue.
            ai_tool (str): The AI tool that runs the interview.
            started (date): The date the interview starts.
            topics (Sequence[InterviewTopic]): The topics of the catalogue.

        Returns:
            InterviewRecord: A draft record, with no answer and no reason.
        """
        self.logger.debug("Beginning a record of %d topics.", len(topics))
        pending = [InterviewTopic(id=item.id, title=item.title, part=item.part) for item in topics]
        record = InterviewRecord(
            project_name=project_name,
            status=RecordStatus.DRAFT,
            catalogue_version=catalogue_version,
            started=started,
            ai_tool=ai_tool,
            topics=pending,
        )
        self.logger.info("Began a draft record of %d topics.", len(pending))
        return record

    def choose(
        self, record: InterviewRecord, question: InterviewQuestion, option_id: str, person: str, on: date
    ) -> InterviewRecord:
        """Record the option the person chose.

        Args:
            record (InterviewRecord): The record given.
            question (InterviewQuestion): The question answered.
            option_id (str): The id of the option chosen.
            person (str): The person who chose.
            on (date): The date of the choice.

        Returns:
            InterviewRecord: A new record.

        Raises:
            SEInterviewOptionUnknown: If the question does not offer the option.
        """
        self._require_topic(record, question)
        for option in question.options:
            if option.id == option_id:
                self.logger.debug("Option %s chosen for %s.", option.id, question.id)
                return self._record(
                    record,
                    question,
                    AnswerState.ANSWERED,
                    on,
                    answer=option.label,
                    option=option.id,
                    given_by=person,
                    source=option.proposed_from,
                )
        self.logger.error("The question %s does not offer the option %s.", question.id, option_id)
        raise SEInterviewOptionUnknown(
            f"Invalid option: {option_id!r}.",
            f"Must be one of the options of {question.id}.",
        )

    def type_answer(
        self, record: InterviewRecord, question: InterviewQuestion, text: str, person: str, on: date
    ) -> InterviewRecord:
        """Record an answer the person typed.

        Args:
            record (InterviewRecord): The record given.
            question (InterviewQuestion): The question answered.
            text (str): The text typed.
            person (str): The person who answered.
            on (date): The date of the answer.

        Returns:
            InterviewRecord: A new record.
        """
        return self._record(
            record,
            question,
            AnswerState.ANSWERED,
            on,
            answer=text.strip(),
            option=self.FREE_OPTION,
            given_by=person,
        )

    def propose(
        self,
        record: InterviewRecord,
        question: InterviewQuestion,
        answer: str,
        proposed_by: str,
        source: Optional[str],
        on: date,
    ) -> InterviewRecord:
        """Record a proposal, which stays a proposal until the person chooses it.

        Args:
            record (InterviewRecord): The record given.
            question (InterviewQuestion): The question the proposal answers.
            answer (str): The proposed text.
            proposed_by (str): Who proposes: ``agent``, ``scan`` or a pack id.
            source (Optional[str]): The file the proposal comes from.
            on (date): The date of the proposal.

        Returns:
            InterviewRecord: A new record.
        """
        return self._record(
            record,
            question,
            AnswerState.PROPOSED,
            on,
            answer=answer,
            proposed_by=proposed_by,
            source=source,
        )

    def leave_open(
        self, record: InterviewRecord, question: InterviewQuestion, reason: str, person: str, on: date
    ) -> InterviewRecord:
        """Leave a topic open, with its reason.

        Args:
            record (InterviewRecord): The record given.
            question (InterviewQuestion): The question left open.
            reason (str): Why it is left open.
            person (str): The person who decided.
            on (date): The date of the decision.

        Returns:
            InterviewRecord: A new record.
        """
        self.logger.debug("Leaving %s with a reason.", question.id)
        text = self._require_reason(reason, question)
        return self._record(record, question, AnswerState.OPEN, on, given_by=person, reason=text)

    def not_applicable(
        self, record: InterviewRecord, question: InterviewQuestion, reason: str, person: str, on: date
    ) -> InterviewRecord:
        """Set a topic not applicable, with its reason.

        Args:
            record (InterviewRecord): The record given.
            question (InterviewQuestion): The question that does not apply.
            reason (str): Why it does not apply.
            person (str): The person who decided.
            on (date): The date of the decision.

        Returns:
            InterviewRecord: A new record.
        """
        self.logger.debug("Leaving %s with a reason.", question.id)
        text = self._require_reason(reason, question)
        return self._record(record, question, AnswerState.NOT_APPLICABLE, on, given_by=person, reason=text)

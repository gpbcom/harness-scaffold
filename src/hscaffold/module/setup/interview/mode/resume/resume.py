from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.ai.tool.enums import AiToolId
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.setup.interview.answer.answer import InterviewAnswer
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.question.question import InterviewQuestion
from hscaffold.model.module.setup.interview.record.enums import RecordStatus
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.enums import TopicState
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic
from hscaffold.module.setup.interview.answer.config.config import InterviewAnswers
from hscaffold.module.setup.interview.mode.report.report import InterviewReport
from hscaffold.module.setup.interview.question.source.source import QuestionSource
from hscaffold.module.setup.interview.record.record import InterviewRecordFile
from hscaffold.module.spec.data.model.gate.gate import StorageGate


class InterviewResume:
    """Resume a paused interview at its next question (UC-F11-04).

    Attributes:
        NON_INTERACTIVE (ClassVar[str]): The refusal when there is no terminal.
        CONFIRMED (ClassVar[str]): The line printed when the record is confirmed.
        LAST_ANSWER (ClassVar[str]): The line naming the latest answer.
        NEXT_QUESTION (ClassVar[str]): The line naming the next question.
        NEXT_TOPIC (ClassVar[str]): The line naming the next topic.
        ALL_STATED (ClassVar[str]): The line printed when every topic has a state.
        WROTE_KEY (ClassVar[str]): The line printed for each key written to ``harness.yaml``.
        DIFFERENT_KEY (ClassVar[str]): The line printed for each key that differs.
        NEXT_STEP (ClassVar[str]): The line naming the tool to continue with.
        STORAGE_WAITING (ClassVar[str]): The line naming what the storage topics wait for.
        roots (ScopeRoots): The folders of the project and of the user.
        source (Optional[QuestionSource]): The question catalogue, none when ``None``.
        tool (Optional[AiToolId]): The tool to continue with, the record's tool when ``None``.
        console (TerminalConsole): The console the lines are printed through.
        logger (Logger): The logger of the flow.

    Notes:
        - **The record is the only state, and ``INTERVIEW.md`` is never written during a resume.**
        - **No answer's text is ever logged.**
    """

    NON_INTERACTIVE: ClassVar[str] = "Resuming the interview needs a person: run it in a terminal."
    CONFIRMED: ClassVar[str] = "The interview is confirmed. Revisit a topic with hscaffold interview --topic <id>."
    LAST_ANSWER: ClassVar[str] = "Last answer: {answer} on {on}."
    NEXT_QUESTION: ClassVar[str] = "Next question: {question} {text}"
    NEXT_TOPIC: ClassVar[str] = "Next topic: {topic} {title}"
    ALL_STATED: ClassVar[str] = "Every topic has a state: review the record with hscaffold interview --review."
    WROTE_KEY: ClassVar[str] = "Wrote {key} to harness.yaml."
    DIFFERENT_KEY: ClassVar[str] = (
        "harness.yaml and the record differ on {key}: "
        "change harness.yaml, or revisit its topic with hscaffold interview --topic."
    )
    NEXT_STEP: ClassVar[str] = "Next: start the interview skill in {tool}."
    STORAGE_WAITING: ClassVar[str] = (
        "The storage topics wait until the personas and the entities are confirmed complete: {missing}."
    )

    def __init__(
        self,
        roots: ScopeRoots,
        source: Optional[QuestionSource] = None,
        tool: Optional[AiToolId] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the resume flow.

        Args:
            roots (ScopeRoots): The folders of the project and of the user.
            source (Optional[QuestionSource]): The question catalogue, none when ``None``.
            tool (Optional[AiToolId]): The tool to continue with, the record's tool when ``None``.
            console (Optional[TerminalConsole]): The console, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.roots = roots
        self.source = source
        self.tool = tool
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _latest(self, record: InterviewRecord) -> Optional[InterviewAnswer]:
        """Find the latest answered answer by date.

        Args:
            record (InterviewRecord): The record.

        Returns:
            Optional[InterviewAnswer]: The latest one, the last in record order on a tie, else ``None``.
        """
        latest: Optional[InterviewAnswer] = None
        for topic in record.topics:
            for answer in topic.answers:
                if answer.state == AnswerState.ANSWERED and (latest is None or answer.on >= latest.on):
                    latest = answer
        self.logger.debug("There is %s latest answer.", "a" if latest else "no")
        return latest

    def _show_answers(self, topic: InterviewTopic) -> None:
        """Print one line per answer already in a topic.

        Args:
            topic (InterviewTopic): The topic.
        """
        for answer in topic.answers:
            text = answer.answer if answer.answer else answer.reason
            self.console.write(f"  {answer.id}  {text if text else ''}  {answer.state.value}")
        self.logger.debug("Showed %d answers of the topic.", len(topic.answers))

    def _show_next(self, record: InterviewRecord) -> None:
        """Print where the interview goes on.

        Args:
            record (InterviewRecord): The record.
        """
        question = self.next_question(record)
        topic = self.next_topic(record)
        self.logger.debug("Naming where the interview goes on.")
        if question is not None and topic is not None:
            self._show_answers(topic)
            self.console.write(self.NEXT_QUESTION.format(question=question.id, text=question.text))
        elif topic is not None:
            self.console.write(self.NEXT_TOPIC.format(topic=topic.id, title=topic.title))
        else:
            self.console.write(self.ALL_STATED)

    def _show_waiting(self, record: InterviewRecord) -> None:
        """Print what the held storage topics wait for.

        Args:
            record (InterviewRecord): The record.
        """
        gate = StorageGate()
        unsettled = (TopicState.PENDING, TopicState.IN_PROGRESS, TopicState.TO_REVIEW)
        held = [topic for topic in record.topics if topic.state in unsettled and gate.holds(record, topic.id)]
        if held:
            self.logger.debug("%d storage topics are held.", len(held))
            self.console.write(self.STORAGE_WAITING.format(missing=", ".join(gate.missing(record))))

    ############################
    # Publicly Exposed Methods #
    ############################

    def next_topic(self, record: InterviewRecord) -> Optional[InterviewTopic]:
        """Find the topic to go on with.

        Args:
            record (InterviewRecord): The record.

        Returns:
            Optional[InterviewTopic]: The first in-progress topic, else the first pending one, else the first to
            review, else ``None``.
        """
        gate = StorageGate()
        for state in (TopicState.IN_PROGRESS, TopicState.PENDING, TopicState.TO_REVIEW):
            for topic in record.topics:
                if topic.state == state and not gate.holds(record, topic.id):
                    self.logger.debug("The next topic is in state %s.", state.value)
                    return topic
        self.logger.debug("Every topic has a state.")
        return None

    def next_question(self, record: InterviewRecord) -> Optional[InterviewQuestion]:
        """Find the question to ask next.

        Args:
            record (InterviewRecord): The record.

        Returns:
            Optional[InterviewQuestion]: The first question of the next topic with no settled answer, else ``None``.
        """
        topic = self.next_topic(record)
        if self.source is None or topic is None:
            return None
        settled = {AnswerState.ANSWERED, AnswerState.OPEN, AnswerState.NOT_APPLICABLE}
        done: List[str] = [answer.id for answer in topic.answers if answer.state in settled]
        for question in self.source.questions(topic.id):
            if question.id not in done:
                return question
        self.logger.debug("Every question of the topic is settled.")
        return None

    def resume(self) -> ExitCode:
        """Resume the interview: show the coverage, carry the keys and name the next question.

        Returns:
            ExitCode: ``ExitCode.SUCCESS``.

        Raises:
            SETerminalNonInteractiveError: If there is no terminal.
            SEInterviewRecordMissing: If the record does not exist.
            SEInterviewRecordConflicted: If the record holds Git conflict markers.
            SEInterviewRecordUnparsable: If the record cannot be parsed.

        Notes:
            - With no terminal nothing is read or written.
        """
        if not self.console.probe.is_interactive():
            self.logger.error("Resuming the interview needs a terminal.")
            raise SETerminalNonInteractiveError(self.NON_INTERACTIVE, "Run it again from a terminal.")
        record = InterviewRecordFile().read(self.roots.project / InterviewRecordFile.RECORD_PATH)
        if record.status == RecordStatus.CONFIRMED:
            self.logger.info("The record is confirmed, nothing to resume.")
            self.console.write(self.CONFIRMED)
            return ExitCode.SUCCESS
        InterviewReport(self.roots, self.console).display(record)
        written, differing = InterviewAnswers().carry(record, self.roots.project)
        for key in written:
            self.console.write(self.WROTE_KEY.format(key=key))
        for key in differing:
            self.console.write(self.DIFFERENT_KEY.format(key=key))
        latest = self._latest(record)
        if latest is not None:
            self.console.write(self.LAST_ANSWER.format(answer=latest.id, on=latest.on.isoformat()))
        self._show_next(record)
        self._show_waiting(record)
        tool = self.tool.value if self.tool is not None else record.ai_tool
        self.console.write(self.NEXT_STEP.format(tool=tool))
        self.logger.info("Resumed the interview with %d keys written.", len(written))
        return ExitCode.SUCCESS

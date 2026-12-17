from __future__ import annotations

# Standard library imports
from datetime import date
from difflib import get_close_matches
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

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
from hscaffold.module.setup.interview.answer.config.carrier import InterviewKeyCarrier
from hscaffold.module.setup.interview.answer.recorder import AnswerRecorder
from hscaffold.module.setup.interview.exception import SEInterviewOptionUnknown, SEInterviewTopicUnknown
from hscaffold.module.setup.interview.record.record import InterviewRecordFile


class InterviewRevisit:
    """Revisit a topic of the interview record after a change (UC-F11-06).

    Attributes:
        NEAREST_MAX (ClassVar[int]): The most topics named when an id is unknown.
        NEXT_STEP (ClassVar[str]): The line that says how to revisit the topic.
        NON_INTERACTIVE (ClassVar[str]): The refusal printed when there is no terminal.
        roots (ScopeRoots): The folders of the project and of the user.
        tool (Optional[AiToolId]): The AI tool named in the next step, the record's by default.
        today (date): The date written on a new answer.
        console (TerminalConsole): The console the topic is shown through.
        logger (Logger): The logger of the revisit.

    Notes:
        - **The old answer is never deleted**: it moves into the history of the new one.
        - A harness answer is written to harness.yaml before the record, so an invalid value changes neither file.
        - **No answer's text is ever logged.**
    """

    NEAREST_MAX: ClassVar[int] = 3
    NEXT_STEP: ClassVar[str] = "Next: start the interview skill in {tool} to revisit {topic}."
    NON_INTERACTIVE: ClassVar[str] = "Showing a topic needs a person: run it in a terminal."

    def __init__(
        self,
        roots: ScopeRoots,
        tool: Optional[AiToolId] = None,
        today: Optional[date] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the revisit.

        Args:
            roots (ScopeRoots): The folders of the project and of the user.
            tool (Optional[AiToolId]): The AI tool of the next step, the record's by default.
            today (Optional[date]): The day of a new answer, today by default.
            console (Optional[TerminalConsole]): The console, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.roots = roots
        self.tool = tool
        self.today = today if today else date.today()
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _line(self, answer: InterviewAnswer) -> str:
        """Write the line of one answer.

        Args:
            answer (InterviewAnswer): The answer to show.

        Returns:
            str: The line, with the count of earlier answers when there are some.
        """
        self.logger.debug("Writing the line of the answer %s.", answer.id)
        text = answer.answer if answer.answer else (answer.reason or "")
        author = answer.given_by or ""
        if answer.proposed_by:
            author = f"{answer.proposed_by}: {answer.source}" if answer.source else answer.proposed_by
        line = f"{answer.id}  {answer.question}  {text}  {answer.state.value}  {author}  {answer.on.isoformat()}"
        if answer.history:
            line += f"  earlier answers: {len(answer.history)}"
        return line

    ############################
    # Publicly Exposed Methods #
    ############################

    def nearest(self, record: InterviewRecord, topic_id: str) -> List[str]:
        """Find the topics closest to an id.

        Args:
            record (InterviewRecord): The record to search.
            topic_id (str): The id that was typed.

        Returns:
            List[str]: Up to ``NEAREST_MAX`` entries ``<id> <title>``, closest first.
        """
        by_id: Dict[str, InterviewTopic] = {item.id: item for item in record.topics}
        by_title: Dict[str, InterviewTopic] = {item.title: item for item in record.topics}
        found: List[InterviewTopic] = []
        for name in get_close_matches(topic_id, list(by_id), n=self.NEAREST_MAX, cutoff=0.4):
            found.append(by_id[name])
        for name in get_close_matches(topic_id, list(by_title), n=self.NEAREST_MAX, cutoff=0.4):
            if by_title[name] not in found:
                found.append(by_title[name])
        self.logger.debug("Found %d topics near the id.", len(found))
        return [f"{item.id} {item.title}" for item in found[: self.NEAREST_MAX]]

    def revise(
        self, record: InterviewRecord, question: InterviewQuestion, answer: str, person: str, on: date
    ) -> InterviewRecord:
        """Replace the answer of a question and keep the old one in its history.

        Args:
            record (InterviewRecord): The record given.
            question (InterviewQuestion): The question revisited.
            answer (str): An option id of the question, or a typed text.
            person (str): The person who answers.
            on (date): The day of the answer.

        Returns:
            InterviewRecord: The record given when the answer is the same, else a new record in review.

        Raises:
            SEInterviewTopicUnknown: If the record lacks the topic of the question.
            SEInterviewOptionUnknown: If the answer is blank.
        """
        topic = record.topic(question.topic_id)
        if topic is None:
            self.logger.error("The record has no topic %s.", question.topic_id)
            raise SEInterviewTopicUnknown(
                f"Invalid topic: {question.topic_id!r}.",
                "Must be a topic of the record.",
            )
        text = answer.strip()
        if not text:
            self.logger.error("The answer to %s is blank.", question.id)
            raise SEInterviewOptionUnknown(f"Invalid answer: {answer!r}.", f"Must name an option of {question.id}.")
        label: str = text
        option: str = AnswerRecorder.FREE_OPTION
        source: Optional[str] = None
        for choice in question.options:
            if choice.id == text:
                label, option, source = choice.label, choice.id, choice.proposed_from
                break
        current: Optional[InterviewAnswer] = None
        for item in topic.answers:
            if item.id == question.id:
                current = item
        if (
            current is not None
            and current.state == AnswerState.ANSWERED
            and current.option == option
            and current.answer == label
        ):
            self.logger.info("The answer to %s is kept.", question.id)
            return record
        history: List[InterviewAnswer] = []
        if current is not None:
            history = [*current.history, current.model_copy(update={"history": []})]
        new = InterviewAnswer(
            id=question.id,
            question=question.text,
            answer=label,
            option=option,
            state=AnswerState.ANSWERED,
            given_by=person,
            source=source,
            on=on,
            harness_key=question.harness_key,
            history=history,
        )
        answers = [new if item.id == question.id else item for item in topic.answers]
        if current is None:
            answers.append(new)
        revised = InterviewTopic(
            id=topic.id, title=topic.title, part=topic.part, state=TopicState.ANSWERED, reason=None, answers=answers
        )
        topics = [revised if item.id == topic.id else item for item in record.topics]
        self.logger.info("Revised the answer to %s.", question.id)
        return record.model_copy(
            update={"topics": topics, "status": RecordStatus.IN_REVIEW, "confirmed_by": None, "confirmed_on": None}
        )

    def save(self, question: InterviewQuestion, answer: str, person: str) -> bool:
        """Revise an answer and write harness.yaml, then the record.

        Args:
            question (InterviewQuestion): The question revisited.
            answer (str): An option id of the question, or a typed text.
            person (str): The person who answers.

        Returns:
            bool: ``True`` when the files were written, ``False`` when the answer is kept.
        """
        file = InterviewRecordFile()
        path = self.roots.project / InterviewRecordFile.RECORD_PATH
        record = file.read(path)
        revised = self.revise(record, question, answer, person, self.today)
        if revised is record:
            self.logger.info("Nothing to write for %s.", question.id)
            return False
        if question.harness_key:
            InterviewKeyCarrier().carry(revised, self.roots.project, overwrite=[question.harness_key])
        file.write(path, revised)
        self.logger.info("Saved the revised answer to %s.", question.id)
        return True

    def show(self, topic_id: str) -> ExitCode:
        """Show a topic with its answers and say how to revisit it.

        Args:
            topic_id (str): The id of the topic.

        Returns:
            ExitCode: ``SUCCESS`` once the topic is shown.

        Raises:
            SETerminalNonInteractiveError: If there is no terminal.
            SEInterviewTopicUnknown: If the record lacks the topic.
        """
        if not self.console.probe.is_interactive():
            self.logger.error("Showing a topic needs a terminal.")
            raise SETerminalNonInteractiveError(self.NON_INTERACTIVE, "Run it again from a terminal.")
        record = InterviewRecordFile().read(self.roots.project / InterviewRecordFile.RECORD_PATH)
        topic = record.topic(topic_id)
        if topic is None:
            self.logger.error("The record has no topic %s.", topic_id)
            near = self.nearest(record, topic_id)
            action = f"Try one of: {', '.join(near)}." if near else "Run hscaffold interview to list the topics."
            raise SEInterviewTopicUnknown(f"Invalid topic: {topic_id!r}.", action)
        self.console.write(f"{topic.id} {topic.title}   state: {topic.state.value}")
        for item in topic.answers:
            self.console.write(self._line(item))
        tool = self.tool.value if self.tool else record.ai_tool
        self.console.write(self.NEXT_STEP.format(tool=tool, topic=topic.id))
        self.logger.info("Showed the topic %s.", topic.id)
        return ExitCode.SUCCESS

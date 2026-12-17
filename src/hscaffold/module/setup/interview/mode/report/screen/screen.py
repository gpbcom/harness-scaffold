from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Sequence

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.record.enums import RecordStatus
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart, TopicState
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic


class InterviewReportScreen(TerminalView[InterviewRecord]):
    """Print screen S-F11-02, the coverage report of the interview record, in plain text.

    Attributes:
        COLUMNS (ClassVar[List[str]]): The keys of one row of counts, in the order of the table.
        HEADINGS (ClassVar[List[str]]): The headings of the table, in the same order after ``Part``.
        PART_ROWS (ClassVar[Dict[str, str]]): The word that names each row of the table.
        NARROW_COLS_MAX (ClassVar[int]): The width under which each part is one line.
        CELL_WIDTH_COLS (ClassVar[int]): The width of one cell of the table.
        TITLE (ClassVar[str]): The first line of the report.
        CONFIRMED (ClassVar[str]): The status of a confirmed record.
        NARROW_ROW (ClassVar[str]): The line of one part under the narrow width.
        PROPOSALS (ClassVar[str]): The heading of the proposals.
        PROPOSAL_LINE (ClassVar[str]): The line of one proposal.
        OPEN_TOPICS (ClassVar[str]): The heading of the open topics.
        OPEN_LINE (ClassVar[str]): The line of one open topic.
        NOT_APPLICABLE (ClassVar[str]): The heading of the topics that do not apply.
        NOT_APPLICABLE_LINE (ClassVar[str]): The line of one reason.
        TO_DO (ClassVar[str]): The heading of the topics to do.
        TO_DO_LINE (ClassVar[str]): The line of one topic to do.
        KEYS (ClassVar[str]): The line of the keys written.
        NO_KEYS (ClassVar[str]): The word for no key.
        COVERAGE (ClassVar[str]): The line of the technical coverage.
        NEXT_CONFIRMED (ClassVar[str]): The next action of a confirmed record.
        NEXT_EMPTY (ClassVar[str]): The next action when nothing is answered.
        NEXT_UNSETTLED (ClassVar[str]): The next action when topics are still to do.
        NEXT_PROPOSALS (ClassVar[str]): The next action when proposals are left.
        NEXT_READY (ClassVar[str]): The next action of a record that can be confirmed.
        NOT_CONFIRMED (ClassVar[str]): The closing line of a record not confirmed.
        console (TerminalConsole): The console everything is printed through.
        logger (Logger): The logger of the screen.

    Notes:
        - Each state is a word, so no colour carries meaning.
        - **Only key names are shown, never a value of ``harness.yaml``.**
    """

    COLUMNS: ClassVar[List[str]] = ["topics", "answered", "proposed", "open", "not-applicable", "to-do"]
    HEADINGS: ClassVar[List[str]] = ["Topics", "Answered", "Proposed", "Open", "Not appl.", "To do"]
    PART_ROWS: ClassVar[Dict[str, str]] = {
        InterviewPart.FUNCTIONAL.value: "Functional",
        InterviewPart.TECHNICAL.value: "Technical",
        "total": "Total",
    }
    NARROW_COLS_MAX: ClassVar[int] = 80
    CELL_WIDTH_COLS: ClassVar[int] = 10
    TITLE: ClassVar[str] = "Interview coverage   {project}   record: {path}   status: {status}"
    CONFIRMED: ClassVar[str] = "confirmed on {day} by {name}"
    NARROW_ROW: ClassVar[str] = (
        "{part}: {topics} topics, answered {answered}, proposed {proposed}, open {open}, "
        "not applicable {not_applicable}, to do {to_do}"
    )
    PROPOSALS: ClassVar[str] = "Proposals to confirm ({count})"
    PROPOSAL_LINE: ClassVar[str] = "{id}  {question}  (Proposed, from {origin})"
    OPEN_TOPICS: ClassVar[str] = "Open topics ({count})"
    OPEN_LINE: ClassVar[str] = "{id}  {title}  {reason}"
    NOT_APPLICABLE: ClassVar[str] = "Not applicable ({count})"
    NOT_APPLICABLE_LINE: ClassVar[str] = "{ids}: {reason}"
    TO_DO: ClassVar[str] = "To do ({count})"
    TO_DO_LINE: ClassVar[str] = "{id}  {title}  {state}"
    KEYS: ClassVar[str] = "Keys written to harness.yaml: {keys}"
    NO_KEYS: ClassVar[str] = "none"
    COVERAGE: ClassVar[str] = "Technical coverage of the catalogue: {asked} of {total} topics asked"
    NEXT_CONFIRMED: ClassVar[str] = "Next step: generate the specifications from the record, then run hscaffold init."
    NEXT_EMPTY: ClassVar[str] = "No question answered yet. Start with `/interview`."
    NEXT_UNSETTLED: ClassVar[str] = "To confirm: give a state to the {count} topics still to do."
    NEXT_PROPOSALS: ClassVar[str] = "To confirm: answer or accept the {count} proposals."
    NEXT_READY: ClassVar[str] = "Every topic has a state. The record can be confirmed."
    NOT_CONFIRMED: ClassVar[str] = "The record is not confirmed: nothing is generated from it."

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the screen.

        Args:
            console (Optional[TerminalConsole]): The console, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_narrow(self) -> bool:
        """Tell whether the console is narrower than ``NARROW_COLS_MAX`` columns.

        Returns:
            bool: ``True`` when the probe width, or else its ``COLUMNS`` variable, is under the limit.
        """
        probe = self.console.probe
        width = probe.width()
        if width is None:
            text = probe.environment.get(probe.COLUMNS_VARIABLE, "").strip()
            width = int(text) if text.isdecimal() else None
        narrow = width is not None and width < self.NARROW_COLS_MAX
        self.logger.debug("The narrow form is %s.", "used" if narrow else "not used")
        return narrow

    def _status(self, record: InterviewRecord) -> str:
        """Build the status of the first line.

        Args:
            record (InterviewRecord): The record.

        Returns:
            str: The status value, or who confirmed the record and when.
        """
        if record.status == RecordStatus.CONFIRMED and record.confirmed_on and record.confirmed_by:
            self.logger.debug("The record is confirmed.")
            return self.CONFIRMED.format(day=record.confirmed_on.isoformat(), name=record.confirmed_by)
        self.logger.debug("The record is %s.", record.status.value)
        return record.status.value

    def _table(self, counts: Dict[str, Dict[str, int]]) -> List[str]:
        """Build the table of counts, or one line per part when the console is narrow.

        Args:
            counts (Dict[str, Dict[str, int]]): The counts of ``counts``.

        Returns:
            List[str]: The lines of the table.
        """
        width = self.CELL_WIDTH_COLS
        self.logger.debug("Built the table of counts.")
        if self._is_narrow():
            return [
                self.NARROW_ROW.format(
                    part=word,
                    topics=counts[key]["topics"],
                    answered=counts[key]["answered"],
                    proposed=counts[key]["proposed"],
                    open=counts[key]["open"],
                    not_applicable=counts[key]["not-applicable"],
                    to_do=counts[key]["to-do"],
                )
                for key, word in self.PART_ROWS.items()
            ]
        lines = ["Part".ljust(width + 2) + "".join(heading.ljust(width) for heading in self.HEADINGS)]
        for key, word in self.PART_ROWS.items():
            cells = "".join(str(counts[key][column]).ljust(width) for column in self.COLUMNS)
            lines.append(word.ljust(width + 2) + cells)
        return [line.rstrip() for line in lines]

    def _to_do(self, record: InterviewRecord) -> List[InterviewTopic]:
        """Give the unsettled topics that hold no proposal, as ``counts`` counts them.

        Args:
            record (InterviewRecord): The record.

        Returns:
            List[InterviewTopic]: The topics of ``record.unsettled_topics`` with no proposed answer.
        """
        return [
            item
            for item in record.unsettled_topics
            if not any(answer.state == AnswerState.PROPOSED for answer in item.answers)
        ]

    def _lists(self, record: InterviewRecord) -> List[str]:
        """Build the lists of proposals, open topics, topics that do not apply and topics to do.

        Args:
            record (InterviewRecord): The record.

        Returns:
            List[str]: The heading and lines of each list that holds something.
        """
        lines: List[str] = []
        proposals = record.proposals
        if proposals:
            lines.append(self.PROPOSALS.format(count=len(proposals)))
            for answer in proposals:
                origin = answer.source or answer.proposed_by
                lines.append(self.PROPOSAL_LINE.format(id=answer.id, question=answer.question, origin=origin))
        open_topics = record.open_topics
        if open_topics:
            lines.append(self.OPEN_TOPICS.format(count=len(open_topics)))
            lines.extend(
                self.OPEN_LINE.format(id=item.id, title=item.title, reason=item.reason or "") for item in open_topics
            )
        not_applicable = record.not_applicable_topics
        if not_applicable:
            lines.append(self.NOT_APPLICABLE.format(count=len(not_applicable)))
            reasons: Dict[str, List[str]] = {}
            for item in not_applicable:
                reasons.setdefault(item.reason or "", []).append(item.id)
            lines.extend(
                self.NOT_APPLICABLE_LINE.format(ids=", ".join(ids), reason=text) for text, ids in reasons.items()
            )
        unsettled = self._to_do(record)
        if unsettled:
            lines.append(self.TO_DO.format(count=len(unsettled)))
            lines.extend(
                self.TO_DO_LINE.format(id=item.id, title=item.title, state=item.state.value) for item in unsettled
            )
        self.logger.debug("Built %d lines of lists.", len(lines))
        return lines

    def _next_action(self, record: InterviewRecord) -> str:
        """Choose the next action line.

        Args:
            record (InterviewRecord): The record.

        Returns:
            str: The first line that applies.
        """
        self.logger.debug("Chose the next action of %d topics.", len(record.topics))
        if record.status == RecordStatus.CONFIRMED:
            return self.NEXT_CONFIRMED
        if not any(item.answers for item in record.topics):
            return self.NEXT_EMPTY
        unsettled = self._to_do(record)
        if unsettled:
            return self.NEXT_UNSETTLED.format(count=len(unsettled))
        if record.proposals:
            return self.NEXT_PROPOSALS.format(count=len(record.proposals))
        return self.NEXT_READY

    ############################
    # Publicly Exposed Methods #
    ############################

    def counts(self, record: InterviewRecord) -> Dict[str, Dict[str, int]]:
        """Count the topics of each part by state, each topic once.

        Args:
            record (InterviewRecord): The record.

        Returns:
            Dict[str, Dict[str, int]]: The counts of ``functional``, ``technical`` and ``total``.
        """
        result = {key: {column: 0 for column in self.COLUMNS} for key in self.PART_ROWS}
        for item in record.topics:
            match item.state:
                case TopicState.ANSWERED:
                    column = "answered"
                case TopicState.OPEN:
                    column = "open"
                case TopicState.NOT_APPLICABLE:
                    column = "not-applicable"
                case _:
                    proposed = any(answer.state == AnswerState.PROPOSED for answer in item.answers)
                    column = "proposed" if proposed else "to-do"
            for key in (item.part.value, "total"):
                result[key]["topics"] += 1
                result[key][column] += 1
        self.logger.debug("Counted %d topics.", result["total"]["topics"])
        return result

    def display(self, record: InterviewRecord, record_path: str, keys: Sequence[str]) -> None:  # type: ignore[override]
        """Print the coverage report of one record, one line at a time.

        Args:
            record (InterviewRecord): The record.
            record_path (str): The path of the record, as shown.
            keys (Sequence[str]): The names of the keys written to ``harness.yaml``.
        """
        counts = self.counts(record)
        lines = [
            self.TITLE.format(project=record.project_name, path=record_path, status=self._status(record)),
            *self._table(counts),
            *self._lists(record),
            self.KEYS.format(keys=", ".join(keys) if keys else self.NO_KEYS),
        ]
        technical = [item for item in record.topics if item.part == InterviewPart.TECHNICAL]
        asked = sum(1 for item in technical if item.state != TopicState.PENDING)
        lines.append(self.COVERAGE.format(asked=asked, total=len(technical)))
        lines.append(self._next_action(record))
        if record.status != RecordStatus.CONFIRMED:
            lines.append(self.NOT_CONFIRMED)
        for line in lines:
            self.console.write(line)
        self.logger.info("Showed the coverage of %d topics.", len(record.topics))

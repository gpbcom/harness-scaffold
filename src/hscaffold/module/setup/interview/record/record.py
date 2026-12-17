from __future__ import annotations

# Standard library imports
import os
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, NoReturn, Optional, Tuple

# Third-party imports
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.answer.answer import InterviewAnswer
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic
from hscaffold.module.setup.interview.exception import (
    SEInterviewRecordConflicted,
    SEInterviewRecordMissing,
    SEInterviewRecordUnparsable,
    SEInterviewRecordUnwritable,
)


class InterviewRecordFile:
    """The ``docs/INTERVIEW.md`` file: its text built from a record, written and read, by this class only.

    Attributes:
        RECORD_PATH (ClassVar[str]): The path of the record, relative to the project.
        BLOCK_NAME (ClassVar[str]): The key of the machine-readable block.
        PROPOSED_MARK (ClassVar[str]): The mark written after a proposed answer.
        EMPTY (ClassVar[str]): The text of a section with nothing in it.
        NEXT_STEP (ClassVar[str]): The text of the next step.
        CONFIRMED_NEXT_STEP (ClassVar[str]): The text of the next step once the record is confirmed.
        CONFLICT_MARKERS (ClassVar[Tuple[str, ...]]): The lines Git writes around a conflict.
        logger (Logger): The logger of the file.

    Notes:
        - **No answer's text is ever logged**, only paths and counts.
        - The text written is the same bytes on every system: UTF-8 and LF line ends (REQ-T07-05).
    """

    RECORD_PATH: ClassVar[str] = "docs/INTERVIEW.md"
    BLOCK_NAME: ClassVar[str] = "interview-record"
    PROPOSED_MARK: ClassVar[str] = "(Proposed)"
    EMPTY: ClassVar[str] = "None"
    NEXT_STEP: ClassVar[str] = (
        "Review and confirm this record, then generate the specifications from it and run hscaffold init."
    )
    CONFIRMED_NEXT_STEP: ClassVar[str] = "Generate the specifications from this record, then run hscaffold init."
    CONFLICT_MARKERS: ClassVar[Tuple[str, ...]] = ("<<<<<<< ", "=======", ">>>>>>> ")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader and writer of the record.

        Args:
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _cell(self, text: Optional[str]) -> str:
        """Make a text fit in a table cell.

        Args:
            text (Optional[str]): The text, or ``None``.

        Returns:
            str: The text with each ``|`` escaped and each line end a space.
        """
        return "" if text is None else text.replace("|", "\\|").replace("\r\n", " ").replace("\n", " ")

    def _table(self, header: List[str], rows: List[List[str]]) -> List[str]:
        """Write a table.

        Args:
            header (List[str]): The column titles.
            rows (List[List[str]]): The cells of each row, already escaped.

        Returns:
            List[str]: The lines of the table.
        """
        self.logger.debug("Writing a table of %d rows.", len(rows))
        lines = ["| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
        lines.extend("| " + " | ".join(row) + " |" for row in rows)
        return lines

    def _answer_text(self, answer: InterviewAnswer) -> str:
        """Give the text of the answer cell.

        Args:
            answer (InterviewAnswer): The answer.

        Returns:
            str: The text, its proposal mark, or its reason.
        """
        self.logger.debug("Writing the answer cell of %s.", answer.id)
        if answer.state in (AnswerState.OPEN, AnswerState.NOT_APPLICABLE):
            return self._cell(answer.reason)
        text = self._cell(answer.answer)
        if answer.state == AnswerState.PROPOSED:
            return f"{text} {self.PROPOSED_MARK}"
        return text

    def _author(self, answer: InterviewAnswer) -> str:
        """Give the text of the given-by cell.

        Args:
            answer (InterviewAnswer): The answer.

        Returns:
            str: The person, or the proposer and its source for a proposal.
        """
        return self._cell(self._proposer(answer) if answer.state == AnswerState.PROPOSED else answer.given_by)

    def _proposer(self, answer: InterviewAnswer) -> str:
        """Give who proposed an answer, and from where.

        Args:
            answer (InterviewAnswer): The proposed answer.

        Returns:
            str: ``<proposed_by>: <source>``, or ``<proposed_by>`` with no source.
        """
        return f"{answer.proposed_by}: {answer.source}" if answer.source else f"{answer.proposed_by}"

    def _topic_lines(self, topic: InterviewTopic) -> List[str]:
        """Write the section of one topic.

        Args:
            topic (InterviewTopic): The topic.

        Returns:
            List[str]: The lines of the section.
        """
        self.logger.debug("Writing the section of topic %s.", topic.id)
        lines = [f"## {topic.id} {topic.title}", "", f"- state: {topic.state.value}"]
        if topic.reason:
            lines.append(f"- reason: {topic.reason}")
        if topic.answers:
            rows = [
                [
                    self._cell(f"{answer.id} {answer.question}"),
                    self._answer_text(answer),
                    answer.state.value,
                    self._author(answer),
                    answer.on.isoformat(),
                    f"`{answer.harness_key}`" if answer.harness_key else "",
                ]
                for answer in topic.answers
            ]
            header = ["Question", "Answer", "State", "Given by", "On", "Key"]
            lines.append("")
            lines.extend(self._table(header, rows))
        return lines

    def _topic_table(self, heading: str, header: List[str], rows: List[List[str]]) -> List[str]:
        """Write a section made of a table, or of ``None``.

        Args:
            heading (str): The heading of the section.
            header (List[str]): The column titles.
            rows (List[List[str]]): The cells of each row.

        Returns:
            List[str]: The lines of the section.
        """
        self.logger.debug("Writing the section %s of %d rows.", heading, len(rows))
        lines = [f"## {heading}", ""]
        if rows:
            lines.extend(self._table(header, rows))
        else:
            lines.append(self.EMPTY)
        return lines

    def _decision_text(self, topic: InterviewTopic) -> str:
        """Join the answered texts of a topic.

        Args:
            topic (InterviewTopic): The topic.

        Returns:
            str: The texts of its answered answers, joined by ``, ``.
        """
        return self._cell(", ".join(item.answer or "" for item in topic.answers if item.state == AnswerState.ANSWERED))

    def _proposal_lines(self, record: InterviewRecord) -> List[str]:
        """Write the proposals to confirm.

        Args:
            record (InterviewRecord): The record.

        Returns:
            List[str]: The lines of the section.
        """
        self.logger.debug("Writing %d proposals.", len(record.proposals))
        lines = ["## Proposals to confirm", ""]
        bullets = [
            f"- {item.id} {item.question}: {item.answer} ({self.PROPOSED_MARK[1:-1]}, from "
            f"{item.source or item.proposed_by})"
            for item in record.proposals
        ]
        lines.extend(bullets if bullets else [self.EMPTY])
        return lines

    def _conflict_line(self, lines: List[str]) -> Optional[int]:
        """Find the first line that is a Git conflict marker.

        Args:
            lines (List[str]): The lines of the file.

        Returns:
            Optional[int]: The 1-based number of the line, or ``None`` when there is no marker.
        """
        start, middle, end = self.CONFLICT_MARKERS
        for number, line in enumerate(lines, start=1):
            if line.startswith(start) or line.startswith(end) or line == middle:
                self.logger.debug("Found a conflict marker at line %d.", number)
                return number
        self.logger.debug("Found no conflict marker in %d lines.", len(lines))
        return None

    def _block_start(self, lines: List[str]) -> Optional[int]:
        """Find the fenced block of the record.

        Args:
            lines (List[str]): The lines of the file.

        Returns:
            Optional[int]: The 0-based index of the opening fence, or ``None`` when there is no such block.
        """
        for index, line in enumerate(lines[:-1]):
            if line.strip() == "```yaml" and lines[index + 1].startswith(f"{self.BLOCK_NAME}:"):
                self.logger.debug("Found the record block at line %d.", index + 1)
                return index
        self.logger.debug("Found no record block in %d lines.", len(lines))
        return None

    def _block_body(self, lines: List[str], fence: int) -> str:
        """Give the text between the fences of the block.

        Args:
            lines (List[str]): The lines of the file.
            fence (int): The 0-based index of the opening fence.

        Returns:
            str: The lines after the opening fence, up to the closing fence or the end of the file.
        """
        body: List[str] = []
        for line in lines[fence + 1 :]:
            if line.strip() == "```":
                break
            body.append(line)
        self.logger.debug("Read a block of %d lines.", len(body))
        return "\n".join(body)

    def _drop_empty_history(self, data: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Remove the ``history`` key of every answer whose history is empty.

        Args:
            data (Dict[str, JsonValue]): The dumped record.

        Returns:
            Dict[str, JsonValue]: The same data, with those keys removed.
        """
        topics = data.get("topics")
        for topic in topics if isinstance(topics, list) else []:
            answers = topic.get("answers") if isinstance(topic, dict) else None
            for answer in answers if isinstance(answers, list) else []:
                if isinstance(answer, dict):
                    self._drop_history_key(answer)
        self.logger.debug("Dropped the empty histories of the block.")
        return data

    def _drop_history_key(self, answer: Dict[str, JsonValue]) -> None:
        """Remove the ``history`` key of an answer and of its entries when it is empty.

        Args:
            answer (Dict[str, JsonValue]): The dumped answer.
        """
        history = answer.get("history")
        self.logger.debug(
            "Dropping the history key of an answer with %d entries.", len(history) if isinstance(history, list) else 0
        )
        if not history:
            answer.pop("history", None)
            return
        for entry in history if isinstance(history, list) else []:
            if isinstance(entry, dict) and not entry.get("history"):
                entry.pop("history", None)

    def _invalid_reason(self, error: Exception) -> str:
        """Give the reason a record is refused, with no answer text.

        Args:
            error (Exception): The exception of the model.

        Returns:
            str: The message of a model exception, or the first problem of a validation error.
        """
        self.logger.debug("Giving the reason of a %s.", type(error).__name__)
        if isinstance(error, ValidationError):
            first = error.errors()[0]
            return f"{'.'.join(str(part) for part in first['loc'])}: {first['msg']}"
        if isinstance(error, SEInvalidModelException):
            return f"{error.cause} {error.action}".strip()
        return type(error).__name__

    def _refuse(self, path: Path, line: int, reason: str, cause: Optional[Exception] = None) -> NoReturn:
        """Refuse a record that cannot be read.

        Args:
            path (Path): The file.
            line (int): The 1-based line the problem is at.
            reason (str): The reason.
            cause (Optional[Exception]): The exception that caused the refusal, if any.

        Raises:
            SEInterviewRecordUnparsable: Always.
        """
        self.logger.error("Cannot parse %s at line %d.", path, line)
        raise SEInterviewRecordUnparsable(
            f"Cannot read {path} at line {line}: {reason}",
            "Fix the file, or restore it from Git, then run the command again.",
        ) from cause

    def _parse(self, path: Path, lines: List[str]) -> InterviewRecord:
        """Parse the machine-readable block of the record.

        Args:
            path (Path): The file, for the messages.
            lines (List[str]): The lines of the file.

        Returns:
            InterviewRecord: The record.

        Raises:
            SEInterviewRecordUnparsable: If there is no block, the YAML is invalid or the model refuses it.
        """
        fence = self._block_start(lines)
        if fence is None:
            self._refuse(path, 1, f"no ``yaml`` block starts with ``{self.BLOCK_NAME}:``.")
        first = fence + 1
        try:
            loaded = yaml.safe_load(self._block_body(lines, fence))
        except yaml.YAMLError as error:
            mark = error.problem_mark if isinstance(error, yaml.MarkedYAMLError) else None
            line = first + 1 + mark.line if mark is not None else first
            self._refuse(path, line, "the YAML does not parse.", error)
        data = loaded.get(self.BLOCK_NAME) if isinstance(loaded, dict) else None
        if not isinstance(data, dict):
            self._refuse(path, first, f"``{self.BLOCK_NAME}`` is not a mapping.")
        try:
            record = InterviewRecord.model_validate(data)
        except (SEInvalidModelException, ValidationError) as error:
            self._refuse(path, first, self._invalid_reason(error), error)
        self.logger.debug("Parsed a record of %d topics.", len(record.topics))
        return record

    def _block_lines(self, record: InterviewRecord) -> List[str]:
        """Write the machine-readable block.

        Args:
            record (InterviewRecord): The record.

        Returns:
            List[str]: The lines of the section.
        """
        self.logger.debug("Dumping the machine-readable block.")
        dumped = self._drop_empty_history(record.model_dump(mode="json", by_alias=True, exclude_none=True))
        data = {self.BLOCK_NAME: dumped}
        body = yaml.safe_dump(data, sort_keys=False, allow_unicode=True)
        return ["## Machine-readable record", "", "```yaml", body.rstrip("\n"), "```"]

    ############################
    # Publicly Exposed Methods #
    ############################

    def to_text(self, record: InterviewRecord) -> str:
        """Build the text of the record.

        Args:
            record (InterviewRecord): The record.

        Returns:
            str: The text, ending with one line feed.
        """
        self.logger.debug("Building the text of %d topics.", len(record.topics))
        header = [
            f"# Interview record: {record.project_name}",
            "",
            f"- status: {record.status.value}",
            f"- catalogue-version: {record.catalogue_version}",
            f"- started: {record.started.isoformat()}",
            f"- ai-tool: {record.ai_tool}",
        ]
        confirmed = record.confirmed_by is not None
        if confirmed:
            header.append(f"- confirmed-by: {record.confirmed_by}")
            header.append(f"- confirmed-on: {record.confirmed_on.isoformat() if record.confirmed_on else ''}")
        sections: List[List[str]] = [header]
        sections.extend(self._topic_lines(topic) for topic in record.topics)
        sections.append(
            self._topic_table(
                "Decisions",
                ["Topic", "Decision"],
                [[self._cell(f"{item.id} {item.title}"), self._decision_text(item)] for item in record.decisions],
            )
        )
        sections.append(self._proposal_lines(record))
        sections.append(
            self._topic_table(
                "Open topics",
                ["Topic", "Reason"],
                [[self._cell(f"{item.id} {item.title}"), self._cell(item.reason)] for item in record.open_topics],
            )
        )
        sections.append(
            self._topic_table(
                "Not applicable",
                ["Topic", "Reason"],
                [
                    [self._cell(f"{item.id} {item.title}"), self._cell(item.reason)]
                    for item in record.not_applicable_topics
                ],
            )
        )
        sections.append(["## Next step", "", self.CONFIRMED_NEXT_STEP if confirmed else self.NEXT_STEP])
        sections.append(self._block_lines(record))
        return "\n\n".join("\n".join(lines) for lines in sections) + "\n"

    def read(self, path: Path) -> InterviewRecord:
        """Read the record from its file, and never change the file.

        Args:
            path (Path): The file to read.

        Returns:
            InterviewRecord: The record of the machine-readable block.

        Raises:
            SEInterviewRecordMissing: If the file does not exist.
            SEInterviewRecordConflicted: If the file holds Git conflict markers.
            SEInterviewRecordUnparsable: If the file cannot be read or parsed.
        """
        if not path.is_file():
            self.logger.error("There is no interview record at %s.", path)
            raise SEInterviewRecordMissing(
                f"There is no interview record at {path}.",
                "Start the interview with hscaffold interview.",
            )
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self._refuse(path, 1, f"the file cannot be read as UTF-8 ({type(error).__name__}).", error)
        lines = text.splitlines()
        conflict = self._conflict_line(lines)
        if conflict is not None:
            self.logger.error("The interview record %s has a conflict marker at line %d.", path, conflict)
            raise SEInterviewRecordConflicted(
                f"The interview record {path} has a Git conflict marker at line {conflict}.",
                "Resolve the conflict, remove the markers, then run the command again.",
            )
        record = self._parse(path, lines)
        self.logger.info("Read %s.", path)
        return record

    def write(self, path: Path, record: InterviewRecord) -> None:
        """Write the record, atomically.

        Args:
            path (Path): The file to write.
            record (InterviewRecord): The record.

        Raises:
            SEInterviewRecordUnwritable: If the file cannot be written.
        """
        text = self.to_text(record)
        temporary: Optional[str] = None
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
            with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as stream:
                stream.write(text)
            os.replace(temporary, path)
        except OSError as error:
            self.logger.error("Cannot write %s: %s.", path, type(error).__name__)
            if temporary is not None:
                Path(temporary).unlink(missing_ok=True)
            raise SEInterviewRecordUnwritable(
                f"Cannot write {path}.",
                "Check that the folder exists and that you may write to it.",
            ) from error
        self.logger.info("Wrote %s.", path)

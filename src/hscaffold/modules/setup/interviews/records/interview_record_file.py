from __future__ import annotations

# Standard library imports
import os
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# Third-party imports
import yaml

# First-party imports
from hscaffold.models.interviews.answers.answer import InterviewAnswer
from hscaffold.models.interviews.answers.enums import AnswerState
from hscaffold.models.interviews.records.record import InterviewRecord
from hscaffold.models.interviews.topics.topic import InterviewTopic
from hscaffold.modules.setup.interviews.exceptions import SEInterviewRecordUnwritable


class InterviewRecordFile:
    """The ``docs/INTERVIEW.md`` file: its text built from a record, and written, by this class only.

    Attributes:
        RECORD_PATH (ClassVar[str]): The path of the record, relative to the project.
        BLOCK_NAME (ClassVar[str]): The key of the machine-readable block.
        PROPOSED_MARK (ClassVar[str]): The mark written after a proposed answer.
        EMPTY (ClassVar[str]): The text of a section with nothing in it.
        NEXT_STEP (ClassVar[str]): The text of the next step.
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

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the writer of the record.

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

    def _block_lines(self, record: InterviewRecord) -> List[str]:
        """Write the machine-readable block.

        Args:
            record (InterviewRecord): The record.

        Returns:
            List[str]: The lines of the section.
        """
        self.logger.debug("Dumping the machine-readable block.")
        data = {self.BLOCK_NAME: record.model_dump(mode="json", by_alias=True, exclude_none=True)}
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
        sections.append(["## Next step", "", self.NEXT_STEP])
        sections.append(self._block_lines(record))
        return "\n\n".join("\n".join(lines) for lines in sections) + "\n"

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

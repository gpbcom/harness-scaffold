from __future__ import annotations

# Standard library imports
import re
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.markdown.markdown_heading_words import MarkdownHeadingWords
from bootstrap_harness.reports.progress.models.events.event_row import EventRow
from bootstrap_harness.reports.progress.models.exceptions import SEProgressRowInvalid
from bootstrap_harness.reports.progress.progress_format import ProgressFormat
from bootstrap_harness.reports.progress.progress_paths import ProgressPaths


class EventsLog:
    """The 📆 Events table of a ticket's ``PROGRESS.md``: timed rows added once, and the person's code review (TKT-10).

    Attributes:
        HEADING (str): The heading of the section.
        HEAD (Tuple[str, str]): The header lines of the table.
        EVENT_TIME (str): The time format of a row, to the minute.
        REVIEW_TIME (str): The time format of a code review, to the second, since it can be a few minutes long.
        EVENT_ROW (re.Pattern[str]): A row of the table.
        REVIEW_STARTED (str): The event of the start of the person's code review.
        REVIEW_ENDED (str): The event of its end.
        PERSON (str): Who a code review is by.
        WORDS (str): The words of the section's heading, whatever icon it has.
        AFTER_EVENTS (Tuple[str, ...]): The words of the ``##`` headings the section goes before.
        TIMINGS_MARKER (str): The marker line the section also goes before.
        paths (ProgressPaths): Finds the ticket's folder.
        formatter (ProgressFormat): Writes the cells.
        logger (Logger): Logger instance.

    Notes:
        **A row already in the table (same time, event, by and result) is not added again** (TKT-23), so the same
        command can run twice.
    """

    HEADING: ClassVar[str] = "## 📆 Events"
    HEAD: ClassVar[Tuple[str, str]] = ("| Time | Event | By | Result |", "| --- | --- | --- | --- |")
    EVENT_TIME: ClassVar[str] = "%Y-%m-%d %H:%M"
    REVIEW_TIME: ClassVar[str] = "%Y-%m-%d %H:%M:%S"
    EVENT_ROW: ClassVar[re.Pattern[str]] = re.compile(r"^\| \d{4}-\d\d-\d\d")
    REVIEW_STARTED: ClassVar[str] = "Code review started by the person"
    REVIEW_ENDED: ClassVar[str] = "Code review ended by the person"
    PERSON: ClassVar[str] = "👤 person"
    WORDS: ClassVar[str] = "Events"
    AFTER_EVENTS: ClassVar[Tuple[str, ...]] = ("Follow-ups", "Timings")
    TIMINGS_MARKER: ClassVar[str] = "<!-- timings -->"

    def __init__(
        self,
        paths: Optional[ProgressPaths] = None,
        formatter: Optional[ProgressFormat] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the log.

        Args:
            paths (Optional[ProgressPaths]): Finds the ticket's folder. Defaults to a new one.
            formatter (Optional[ProgressFormat]): Writes the cells. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.paths = paths if paths else ProgressPaths(logger=self.logger)
        self.formatter = formatter if formatter else ProgressFormat(self.logger)

    ############################
    # Internal Helpers Methods #
    ############################

    def _same_row(self, line: str) -> str:
        """Return a row of the table with its spacing normalised, to tell whether a row is already there.

        Args:
            line (str): A row of the events table.

        Returns:
            str: The row with its spacing normalised.
        """
        return " | ".join(part.strip() for part in line.strip().strip("|").split(" | "))

    def _events_table(self, lines: List[str]) -> Tuple[int, int]:
        """Return where the table of ``lines`` starts and ends, made when missing, as indices into ``lines``.

        Args:
            lines (List[str]): The lines of the document, changed in place when the table is missing.

        Returns:
            Tuple[int, int]: The index where the table starts and the index where it ends.

        Notes:
            ``lines`` is changed in place when the section or its table is missing: the section goes before the follow-ups
            and the timings, or at the end.
        """  # noqa: E501
        self.logger.debug(
            "Returning where the table of ``lines`` starts and ends, made when missing, as indices into ``lines``."
        )
        words = MarkdownHeadingWords()
        heading = words.find(lines, 2, self.WORDS)
        if heading is None:
            where = next(
                (
                    i
                    for i, line in enumerate(lines)
                    if line.strip() == self.TIMINGS_MARKER
                    or (words.level(line) == 2 and words.words(line) in self.AFTER_EVENTS)
                ),
                len(lines),
            )
            lines[where:where] = [self.HEADING, "", *self.HEAD, ""]
            heading = where
        following = next((i for i in range(heading + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
        start = next((i for i in range(heading + 1, following) if lines[i].startswith("|")), None)
        if start is None:
            lines[heading + 1 : heading + 1] = ["", *self.HEAD]
            start = heading + 2
        end = start
        while end + 1 < len(lines) and lines[end + 1].startswith("|"):
            end += 1
        return start, end

    ############################
    # Publicly Exposed Methods #
    ############################

    def parse_row(self, text: str) -> Tuple[str, str, str]:
        """Return the event, by and result of a row written as ``| event | by | result |``, as the workflows note them.

        Args:
            text (str): The row.

        Returns:
            Tuple[str, str, str]: The event, who did it and the result. The event may hold a pipe of its own: the last
                two cells are the by and the result.

        Raises:
            SEProgressRowInvalid: When the row has fewer than three cells.
        """
        self.logger.debug("Returning the event, by and result of a row of the Events table.")
        parts = [part.strip() for part in text.strip().strip("|").split("|")]
        if len(parts) < 3:
            self.logger.error("A row of the Events table has %d cells and needs three.", len(parts))
            raise SEProgressRowInvalid(f"A row needs an event, a by and a result: {text!r}.")
        return "|".join(parts[:-2]).strip(), parts[-2], parts[-1]

    def add_events(
        self, ticket: str, rows: List[EventRow], path: Optional[Path] = None, once: bool = True
    ) -> List[str]:
        """Append each row missing from the 📆 Events table of the ticket's ``PROGRESS.md``.

        Args:
            ticket (str): The ticket ID.
            rows (List[EventRow]): The rows to add.
            path (Optional[Path]): The file to change instead of the ticket's ``PROGRESS.md``.
            once (bool): Whether a row already in the table is left out. Off when the caller judged the row new.

        Returns:
            List[str]: The lines added. The file and the table are made when missing.
        """
        target = path if path is not None else self.paths.ticket_folder(ticket) / "PROGRESS.md"
        text = target.read_text(encoding="utf-8") if target.is_file() else f"# 🎫 {ticket}: Progress\n"
        lines = text.splitlines()
        start, end = self._events_table(lines)
        present: Set[str] = {self._same_row(line) for line in lines[start : end + 1]}
        added: List[str] = []
        for when, event, by, result in rows:
            cell = self.formatter.cell
            line = f"| {cell(when)} | {cell(event)} | {cell(by)} | {cell(result)} |"
            if not once or self._same_row(line) not in present:
                present.add(self._same_row(line))
                added.append(line)
        if added:
            lines[end + 1 : end + 1] = added
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8")
            self.logger.info("Added %d rows to the events of %s.", len(added), target)
        return added

    def review_event(self, ticket: str, start: bool, path: Optional[Path] = None) -> List[str]:
        """Record the start or the end of the person's code review (TKT-18), unless it is already recorded.

        Args:
            ticket (str): The ticket ID.
            start (bool): ``True`` for the start of the review, ``False`` for its end.
            path (Optional[Path]): The file to change instead of the ticket's ``PROGRESS.md``.

        Returns:
            List[str]: The lines added, none when it was already recorded.

        Notes:
            A start is not recorded again while a review is open (its last code review row is a start), nor an end
            while it is closed: running the command twice adds nothing (TKT-23).
        """
        target = path if path is not None else self.paths.ticket_folder(ticket) / "PROGRESS.md"
        text = target.read_text(encoding="utf-8") if target.is_file() else ""
        marks = [
            line for line in text.splitlines() if self.EVENT_ROW.match(line) and ("| " + self.REVIEW_STARTED) in line
        ]
        marks += [
            line for line in text.splitlines() if self.EVENT_ROW.match(line) and ("| " + self.REVIEW_ENDED) in line
        ]
        ordered = [line for line in text.splitlines() if line in marks]
        last = ordered[-1] if ordered else ""
        if (start and self.REVIEW_STARTED in last) or (not start and self.REVIEW_ENDED in last):
            self.logger.debug("The code review of %s is already recorded.", ticket)
            return []
        event, result = (self.REVIEW_STARTED, "👀") if start else (self.REVIEW_ENDED, "✅")
        row = EventRow(time.strftime(self.REVIEW_TIME), event, self.PERSON, result)
        return self.add_events(ticket, [row], target, once=False)

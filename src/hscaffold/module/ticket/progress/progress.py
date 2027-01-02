from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.document.icon.icon import DocumentIcons


class TicketProgressFile:
    """The ``PROGRESS.md`` of a ticket: its header, its assumptions, its events and its follow-ups.

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the file.
        HEADER (ClassVar[str]): The header line, ``{ticket}`` being the name of the ticket's folder.
        ASSUMPTIONS (ClassVar[str]): The heading of the assumptions section.
        EVENTS (ClassVar[str]): The heading of the events section.
        FOLLOW_UPS (ClassVar[str]): The heading of the follow-ups section.
        TITLE_ENTRY (ClassVar[str]): The icon entry of the title.
        ASSUMPTIONS_ENTRY (ClassVar[str]): The icon entry of the assumptions section.
        EVENTS_ENTRY (ClassVar[str]): The icon entry of the events section.
        FOLLOW_UPS_ENTRY (ClassVar[str]): The icon entry of the follow-ups section.
        MOMENT_FORMAT (ClassVar[str]): The format of the UTC time of an event.
        folder (Path): The folder of the ticket.
        path (Path): The file, in the folder.
        text_file (TextFile): The reader and writer of the text.
        icons (DocumentIcons): The document icon list.
        heading (DocumentHeading): Compares headings by their words.
        logger (Logger): The logger of the file.

    Notes:
        - Headings are found by their words, so a file written without icons is extended as it is.
        - Only the two sections are edited: any other text of the file is kept as it is.
        - The assumptions section is always written before the events section, and the follow-ups after it.
        - **No assumption and no event text is logged**, only counts and paths.
    """

    FILE_NAME: ClassVar[str] = "PROGRESS.md"
    HEADER: ClassVar[str] = "# Progress of {ticket}"
    ASSUMPTIONS: ClassVar[str] = "## Assumptions"
    EVENTS: ClassVar[str] = "## Events"
    FOLLOW_UPS: ClassVar[str] = "## Follow-ups"
    TITLE_ENTRY: ClassVar[str] = "ticket"
    ASSUMPTIONS_ENTRY: ClassVar[str] = "assumptions"
    EVENTS_ENTRY: ClassVar[str] = "events"
    FOLLOW_UPS_ENTRY: ClassVar[str] = "follow-ups"
    MOMENT_FORMAT: ClassVar[str] = "%Y-%m-%dT%H:%M:%SZ"

    def __init__(
        self,
        folder: Path,
        text_file: Optional[TextFile] = None,
        icons: Optional[DocumentIcons] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the progress file of a ticket.

        Args:
            folder (Path): The folder of the ticket.
            text_file (Optional[TextFile]): The reader and writer to use, a new one when ``None``.
            icons (Optional[DocumentIcons]): The icon list to use, the shipped one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.folder = folder
        self.path = folder / self.FILE_NAME
        self.text_file = text_file if text_file else TextFile()
        self.icons = icons if icons else DocumentIcons()
        self.heading = DocumentHeading()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _lines(self) -> List[str]:
        """Read the lines of the file.

        Returns:
            List[str]: The lines, empty when the file is absent.
        """
        if not self.path.exists():
            self.logger.debug("%s is absent.", self.path)
            return []
        return self.text_file.read(self.path).split(TextFile.LINE_END)

    def _section(self, lines: List[str], heading: str) -> Optional[List[int]]:
        """Find the bounds of a section.

        Args:
            lines (List[str]): The lines of the file.
            heading (str): The heading of the section.

        Returns:
            Optional[List[int]]: The index of the heading and the index after its last non-blank line, or ``None``.
        """
        found = [index for index, line in enumerate(lines) if self.heading.same(line, heading)]
        if not found:
            self.logger.debug("No %s section.", heading)
            return None
        start = found[0]
        end = start + 1
        for index in range(start + 1, len(lines)):
            if lines[index].startswith("## "):
                break
            if lines[index].strip():
                end = index + 1
        return [start, end]

    def _title(self) -> str:
        """Write the title line of a new file, with its icon.

        Returns:
            str: The title line.
        """
        return self.icons.heading(1, self.TITLE_ENTRY, self.HEADER.format(ticket=self.folder.name).split(" ", 1)[1])

    def _written(self, heading: str) -> str:
        """Give the heading of a new section, with its icon.

        Args:
            heading (str): The heading of the section, by its words.

        Returns:
            str: The heading line to write.
        """
        entries = {
            self.ASSUMPTIONS: self.ASSUMPTIONS_ENTRY,
            self.EVENTS: self.EVENTS_ENTRY,
            self.FOLLOW_UPS: self.FOLLOW_UPS_ENTRY,
        }
        entry = entries[heading]
        self.logger.debug("Writing the heading of the %s entry.", entry)
        return self.icons.heading(2, entry, heading.split(" ", 1)[1])

    def _items(self, heading: str) -> List[str]:
        """Read the bullet texts of a section.

        Args:
            heading (str): The heading of the section.

        Returns:
            List[str]: The text after each ``- `` of the section.
        """
        lines = self._lines()
        bounds = self._section(lines, heading)
        if bounds is None:
            return []
        items = [line[2:] for line in lines[bounds[0] + 1 : bounds[1]] if line.startswith("- ")]
        self.logger.debug("Read %d items under %s.", len(items), heading)
        return items

    def _add(self, heading: str, items: List[str]) -> None:
        """Append bullets to a section, creating the section and the file when needed.

        Args:
            heading (str): The heading of the section.
            items (List[str]): The bullet texts, written as ``- <text>``.
        """
        lines = self._lines()
        if not lines:
            lines = [self._title()]
        while lines and lines[-1] == "":
            lines.pop()
        bounds = self._section(lines, heading)
        bullets = ["- " + item for item in items]
        if bounds is not None:
            lines[bounds[1] : bounds[1]] = bullets
        elif heading == self.ASSUMPTIONS and any(self.heading.same(line, self.EVENTS) for line in lines):
            at = next(index for index, line in enumerate(lines) if self.heading.same(line, self.EVENTS))
            lines[at:at] = [self._written(heading), "", *bullets, ""]
        else:
            lines.extend(["", self._written(heading), "", *bullets])
        self.text_file.write(self.path, TextFile.LINE_END.join(lines) + TextFile.LINE_END)
        self.logger.info("Added %d items under %s in %s.", len(items), heading, self.path)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> None:
        """Write the header line and nothing else, unless the file exists."""
        if self.path.exists():
            self.logger.debug("%s exists and is left as it is.", self.path)
            return
        self.text_file.write(self.path, self._title() + TextFile.LINE_END)
        self.logger.info("Created %s.", self.path)

    def assumptions(self) -> List[str]:
        """Read the assumptions.

        Returns:
            List[str]: The assumptions, empty when the file or the section is absent.
        """
        return self._items(self.ASSUMPTIONS)

    def add_assumptions(self, assumptions: List[str]) -> None:
        """Add assumptions, each as one bullet and none twice.

        Args:
            assumptions (List[str]): The assumptions, a line break inside one becoming a space.
        """
        known = self.assumptions()
        fresh: List[str] = []
        for assumption in assumptions:
            text = " ".join(assumption.splitlines())
            if text not in known and text not in fresh:
                fresh.append(text)
        if not fresh:
            self.logger.debug("No new assumption to add.")
            return
        self._add(self.ASSUMPTIONS, fresh)

    def events(self) -> List[str]:
        """Read the events, oldest first.

        Returns:
            List[str]: The text of each event, without its time.
        """
        return [item.split(" ", 1)[-1] for item in self._items(self.EVENTS)]

    def stamped(self, prefix: str) -> List[Tuple[datetime, str]]:
        """Read the times and texts of the events whose text starts with a prefix.

        Args:
            prefix (str): The start of the text of the events, after their time.

        Returns:
            List[Tuple[datetime, str]]: The UTC time and the text of each event, oldest first, empty when the file or
            the section is absent.

        Notes:
            - An event whose time is not written as ``MOMENT_FORMAT`` is skipped with a warning.
            - Events of the same time keep the order of the file.
        """
        found: List[Tuple[datetime, str]] = []
        for item in self._items(self.EVENTS):
            stamp, _, text = item.partition(" ")
            if not text.startswith(prefix):
                continue
            try:
                moment = datetime.strptime(stamp, self.MOMENT_FORMAT)
            except ValueError:
                self.logger.warning("Skipped an event of %s whose time cannot be read.", self.path)
                continue
            found.append((moment.replace(tzinfo=UTC), text))
        self.logger.debug("Read %d stamped events from %s.", len(found), self.path)
        return sorted(found, key=lambda event: event[0])

    def moments(self, prefix: str) -> List[datetime]:
        """Read the times of the events whose text starts with a prefix.

        Args:
            prefix (str): The start of the text of the events, after their time.

        Returns:
            List[datetime]: The UTC times, oldest first, empty when the file or the section is absent.

        Notes:
            - An event whose time is not written as ``MOMENT_FORMAT`` is skipped with a warning.
        """
        found = [moment for moment, _ in self.stamped(prefix)]
        self.logger.debug("Read %d moments from %s.", len(found), self.path)
        return found

    def add_event(self, text: str, moment: Optional[datetime] = None) -> None:
        """Add one event, stamped with its UTC time.

        Args:
            text (str): The event, a line break inside it becoming a space.
            moment (Optional[datetime]): The time of the event, now when ``None``.
        """
        when = (moment if moment else datetime.now(UTC)).astimezone(UTC)
        line = when.strftime(self.MOMENT_FORMAT) + " " + " ".join(text.splitlines())
        self.logger.debug("Adding an event stamped %s.", when.strftime(self.MOMENT_FORMAT))
        self._add(self.EVENTS, [line])

    def follow_ups(self) -> List[str]:
        """Read the follow-ups.

        Returns:
            List[str]: The follow-ups, empty when the file or the section is absent.
        """
        return self._items(self.FOLLOW_UPS)

    def add_follow_ups(self, follow_ups: List[str]) -> None:
        """Add follow-ups, each as one bullet and none twice.

        Args:
            follow_ups (List[str]): The follow-ups, a line break inside one becoming a space.
        """
        known = self.follow_ups()
        fresh: List[str] = []
        for follow_up in follow_ups:
            text = " ".join(follow_up.splitlines())
            if text not in known and text not in fresh:
                fresh.append(text)
        if not fresh:
            self.logger.debug("No new follow-up to add.")
            return
        self._add(self.FOLLOW_UPS, fresh)

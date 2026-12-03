from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.tickets.tree.documents.changes_table import ChangesTable
from bootstrap_harness.tickets.tree.documents.document_links import DocumentLinks
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates


class TicketDocuments:
    """The check of a ticket's ``EXPLAIN.md`` and ``IMPLEMENTATION.md`` before its commit (TKT-14).

    Attributes:
        DOCUMENTS (Tuple[str, ...]): The documents checked.
        LINK_PATTERN (re.Pattern[str]): A Markdown link, its text and its target.
        CODE_SPAN_PATTERN (re.Pattern[str]): A code span on one line.
        PATH_AND_LINE_PATTERN (re.Pattern[str]): A path, with a line or range, as a code span may write it.
        PLAIN_PATH_PATTERN (re.Pattern[str]): A path with a suffix, and a line, in plain text.
        table (ChangesTable): Checks the changes table.
        links (DocumentLinks): Checks the links.
        states (TicketStates): Reads the tickets' states.
        homes (TicketHomes): Finds the tickets' homes.
        logger (Logger): Logger instance.

    Notes:
        The changes table is up to date, no ``{{...}}`` placeholder of the template is left, every file and line
        mentioned is a clickable relative link, and every link resolves. ``finish`` refuses to commit while a problem
        is found.
    """

    DOCUMENTS: ClassVar[Tuple[str, ...]] = ("EXPLAIN.md", "IMPLEMENTATION.md")
    LINK_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"\[((?:[^\[\]]|\[[^\]]*\])*)\]\(([^)\s]+)\)")
    CODE_SPAN_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"`([^`\n]+)`")
    PATH_AND_LINE_PATTERN: ClassVar[re.Pattern[str]] = re.compile(
        r"^(?P<path>[\w.@/-]+?)(?::(?P<first>\d+)(?:-(?P<last>\d+))?)?$"
    )
    PLAIN_PATH_PATTERN: ClassVar[re.Pattern[str]] = re.compile(
        r"(?<![\w/.:@-])(?P<path>[\w.@-]+(?:/[\w.@-]+)*\.\w+)(?::(?P<first>\d+))?"
    )

    def __init__(
        self,
        table: Optional[ChangesTable] = None,
        links: Optional[DocumentLinks] = None,
        states: Optional[TicketStates] = None,
        homes: Optional[TicketHomes] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check of the documents.

        Args:
            table (Optional[ChangesTable]): Checks the changes table. Defaults to a new one.
            links (Optional[DocumentLinks]): Checks the links. Defaults to a new one.
            states (Optional[TicketStates]): Reads the states. Defaults to those of ``table``.
            homes (Optional[TicketHomes]): Finds the homes. Defaults to those of ``table``.
            logger (Optional[Logger]): Logger instance.
        """
        self.table = table if table else ChangesTable()
        self.links = links if links else DocumentLinks()
        self.states = states if states else self.table.states
        self.homes = homes if homes else self.table.homes
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _document_problems(self, top: Path, folder: Path, name: str) -> List[str]:
        """Return the problems of one document.

        Args:
            top (Path): The ticket's home.
            folder (Path): The ticket's folder.
            name (str): The document.

        Returns:
            List[str]: The problems, one sentence each.
        """
        self.logger.debug("Document problems: top %s, folder %s.", top, folder)
        path = folder / name
        if not path.is_file():
            return [f"{name}: missing."]
        problems: List[str] = []
        prose = self.links.strip_non_prose(path.read_text(encoding="utf-8"))
        if "{{" in prose:
            problems.append(f"{name}: a {{{{...}}}} placeholder of the template is left.")
        for found in self.LINK_PATTERN.finditer(prose):
            problems.extend(self.links.link_problems(folder, name, found.group(1), found.group(2)))
        outside_links = self.LINK_PATTERN.sub(" ", prose)
        for span in self.CODE_SPAN_PATTERN.finditer(outside_links):
            named = self.PATH_AND_LINE_PATTERN.match(span.group(1).strip())
            if named and self.links.is_known_file(top, folder, named.group("path")):
                problems.append(
                    f"{name}: `{span.group(1)}` is not clickable. Write it as a link, such as "
                    f"[`{span.group(1)}`]({self.table.REPO_FROM_TICKET_FOLDER}{named.group('path')}"
                    f"{'#L' + named.group('first') if named.group('first') else ''})."
                )
        for plain in self.PLAIN_PATH_PATTERN.finditer(self.CODE_SPAN_PATTERN.sub(" ", outside_links)):
            path_text = plain.group("path")
            if self.links.is_known_file(top, folder, path_text) and ("/" in path_text or plain.group("first")):
                problems.append(f"{name}: {plain.group(0)} is not clickable. Write it as a link to the file and line.")
        return problems

    ############################
    # Publicly Exposed Methods #
    ############################

    def problems(self, top: Path, ticket: str) -> List[str]:
        """Return every problem of ``EXPLAIN.md`` and ``IMPLEMENTATION.md``.

        Args:
            top (Path): The checkout the command runs in.
            ticket (str): The ticket ID.

        Returns:
            List[str]: The problems, one sentence each.
        """
        top = self.homes.require_home(top, ticket)
        folder = top / self.states.ticket_folder(ticket)
        problems: List[str] = []
        try:
            message, code = self.table.changes(top, ticket, self.table.CHECK)
            if code:
                problems.append(message)
        except SETicketTreeError as error:
            problems.append(f"EXPLAIN.md: {error}")
        for name in self.DOCUMENTS:
            problems.extend(self._document_problems(top, folder, name))
        self.logger.debug("The documents of %s have %d problems.", ticket, len(problems))
        return problems

    def documents(self, top: Path, ticket: str) -> Tuple[str, int]:
        """Check the ticket's documents.

        Args:
            top (Path): The checkout the command runs in.
            ticket (str): The ticket ID.

        Returns:
            Tuple[str, int]: The problems, one per line, and 1 when there is any, else 0.
        """
        self.logger.debug("Documents: top %s, ticket %s.", top, ticket)
        problems = self.problems(top, ticket)
        return "\n".join(problems), 1 if problems else 0

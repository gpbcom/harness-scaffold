from __future__ import annotations

# Standard library imports
import posixpath
import re
from functools import partial
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Pattern, Tuple

# First-party imports
from bootstrap_harness.github.board.board_config import BoardConfig
from bootstrap_harness.reports.gantt.roadmap.roadmap_pages import RoadmapPages
from bootstrap_harness.reports.gantt.roadmap.ticket_text import TicketText


class BoardRoadmap:
    """The phases, the epics and the tickets of the roadmap, read from its pages, with their links made absolute.

    Attributes:
        LINK (Pattern[str]): A Markdown link of a roadmap cell, with its label and its target as groups 1 and 2.
        EPIC_ID (Pattern[str]): The ID of an epic.
        TICKET_ROW (Pattern[str]): The first cell of a ticket's row, with its ID and its phase.
        SPRINT_ROW (Pattern[str]): The first cell of a sprint's row.
        config (BoardConfig): Where the board lives.
        pages (RoadmapPages): The phase pages.
        text (TicketText): The reading of tickets and cells.
        logger (Logger): Logger instance.

    Notes:
        - The relative links of a cell become GitHub links, so that they work in an issue.
        - A ticket row has two shapes: the sprint table (``ID | sprint | epic | delivers | done when``) and the
          ticket table of the phase page; the first is read first, the second fills what the first lacks.
    """

    LINK: ClassVar[Pattern[str]] = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
    EPIC_ID: ClassVar[Pattern[str]] = re.compile(r"^E\d+\.\d+$")
    TICKET_ROW: ClassVar[Pattern[str]] = re.compile(r"^\**\[?(T(\d+)\.\d+)\]?(?:\(#[^)]+\))?\**\s*(.*)$")
    SPRINT_ROW: ClassVar[Pattern[str]] = re.compile(r"^\[?(S\d+)")

    def __init__(
        self,
        config: Optional[BoardConfig] = None,
        pages: Optional[RoadmapPages] = None,
        text: Optional[TicketText] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader.

        Args:
            config (Optional[BoardConfig]): Where the board lives. Defaults to the environment's repository.
            pages (Optional[RoadmapPages]): The phase pages. Defaults to those of the configuration's roadmap.
            text (Optional[TicketText]): The reading of tickets and cells.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.config = config if config else BoardConfig()
        self.pages = pages if pages else RoadmapPages(self.config.paths)
        self.text = text if text else TicketText()

    ############################
    # Internal Helpers Methods #
    ############################

    def _fix_link(self, page: str, match: re.Match[str]) -> str:
        """Rewrite one Markdown link of a cell to a GitHub link, leaving an absolute link as it is.

        Args:
            page (str): The phase page the cell is in.
            match (re.Match[str]): The link, with its label and its target as groups 1 and 2.

        Returns:
            str: The link, with its target made absolute.
        """
        label, target = match.group(1), match.group(2)
        if re.match(r"^[a-z]+:", target):
            self.logger.debug("The link to %s is absolute and kept.", target)
            return match.group(0)
        if target.startswith("#"):
            return f"[{label}]({self.config.blob}{page}{target})"
        self.logger.debug("Made the link to %s absolute.", target)
        return f"[{label}]({self.config.tree}{posixpath.normpath(posixpath.join(self.config.roadmap_path, target))})"

    ############################
    # Publicly Exposed Methods #
    ############################

    def absolute(self, text: str, page: str) -> str:
        """Rewrite the relative links of a roadmap cell to GitHub links, so they work in an issue.

        Args:
            text (str): The cell.
            page (str): The phase page the cell is in.

        Returns:
            str: The cell, with absolute links and its ``<br>`` as new lines.
        """
        return self.LINK.sub(partial(self._fix_link, page), text).replace("<br>", "\n")

    def read(self) -> Tuple[List[Dict[str, str]], List[Dict[str, str]], List[Dict[str, str]]]:
        """Return the phases, the epics and the tickets of the roadmap, read from its pages.

        Returns:
            Tuple[List[Dict[str, str]], List[Dict[str, str]], List[Dict[str, str]]]: The phases, the epics and the
            tickets.
        """
        cells, expand, short = self.text.cells, self.text.expand, self.text.short
        found = self.pages.phases()
        epics: List[Dict[str, str]] = []
        tickets: List[Dict[str, str]] = []
        for phase in found:
            number, page = int(phase["number"]), phase["page"]
            text = (self.config.roadmap / page).read_text(encoding="utf-8")
            epic_of: Dict[str, str] = {}
            sprint_of: Dict[str, str] = {}
            for line in text.splitlines():
                row = cells(line) if line.startswith("|") else []
                if row and self.EPIC_ID.match(row[0]) and len(row) >= 5:
                    epics.append(
                        {
                            "id": row[0],
                            "phase": f"P{number}",
                            "name": row[1],
                            "page": page,
                            "delivers": self.absolute(row[2], page),
                            "where": self.absolute(row[3], page),
                            "tasks": self.absolute(row[5], page) if len(row) > 5 else "",
                        }
                    )
                    for ticket in expand(re.sub(r"\]\(#[^)]+\)", "", row[4].replace("[", ""))):
                        epic_of.setdefault(ticket, row[0])
                match = self.SPRINT_ROW.match(row[0]) if row else None
                if match and len(row) > 2 and re.search(r"T\d+\.\d+", row[2]):
                    for ticket in expand(row[2]):
                        sprint_of.setdefault(ticket, match.group(1))
            seen = set()
            for line in text.splitlines():
                row = cells(line) if line.startswith("|") else []
                match = self.TICKET_ROW.match(row[0]) if row else None
                if not match or int(match.group(2)) != number or match.group(1) in seen:
                    continue
                seen.add(match.group(1))
                if len(row) >= 5 and re.match(r"^S\d+$", row[1]):
                    epic = re.sub(r"[\[\]]|\(#[^)]+\)", "", row[2])
                    tickets.append(
                        {
                            "id": match.group(1),
                            "phase": f"P{number}",
                            "sprint": row[1],
                            "epic": epic,
                            "title": short(row[3]),
                            "delivers": self.absolute(row[3], page),
                            "where": "",
                            "done_when": self.absolute(row[4], page),
                            "page": page,
                        }
                    )
                else:
                    tickets.append(
                        {
                            "id": match.group(1),
                            "phase": f"P{number}",
                            "sprint": sprint_of.get(match.group(1), ""),
                            "epic": epic_of.get(match.group(1), ""),
                            "title": short(match.group(3) or row[1]),
                            "delivers": self.absolute(row[1], page),
                            "where": self.absolute(row[2], page),
                            "done_when": self.absolute(row[-1], page),
                            "page": page,
                        }
                    )
        self.logger.debug("Read %d phases, %d epics and %d tickets.", len(found), len(epics), len(tickets))
        return found, epics, tickets

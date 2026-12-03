from __future__ import annotations

# Standard library imports
import datetime as dt
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.gantt.models.exceptions import SERoadmapMismatchError
from bootstrap_harness.reports.gantt.roadmap.roadmap_paths import RoadmapPaths
from bootstrap_harness.reports.gantt.roadmap.ticket_text import TicketText


class RoadmapPages:
    """The phase pages of the roadmap: the phases, their dates and colours, and each ticket's row.

    Attributes:
        PHASE_GLOB (str): The glob of the phase pages, whatever their number.
        PHASE_PAGE (re.Pattern[str]): The name of a phase page.
        PHASE_TITLE (re.Pattern[str]): The title of a phase page, ``# 🛣️ P0: Foundations``.
        PHASE_DATES (re.Pattern[str]): A phase's line in the Mermaid gantt of ``phases/README.md``.
        PHASE_COLOURS (List[Tuple[str, str]]): The light and dark colour of each phase, cycled past the last.
        paths (RoadmapPaths): Where the roadmap is.
        text (TicketText): The reading of tickets and cells.
        logger (Logger): Logger instance.
    """

    PHASE_GLOB: ClassVar[str] = "[0-9][0-9]-p*.md"
    PHASE_PAGE: ClassVar[re.Pattern[str]] = re.compile(r"^\d\d-p(\d+)-[\w-]+\.md$")
    PHASE_TITLE: ClassVar[re.Pattern[str]] = re.compile(r"^# \S+ P(\d+): (.+)$", re.MULTILINE)
    PHASE_DATES: ClassVar[re.Pattern[str]] = re.compile(
        r"^\s+P(\d+) [^:\n]+:p\1, (\d{4}-\d\d-\d\d), (\d{4}-\d\d-\d\d)", re.MULTILINE
    )
    PHASE_COLOURS: ClassVar[List[Tuple[str, str]]] = [
        ("475569", "94a3b8"),
        ("1d4ed8", "60a5fa"),
        ("0e7490", "22d3ee"),
        ("6d28d9", "a78bfa"),
        ("15803d", "4ade80"),
        ("4338ca", "818cf8"),
        ("c2410c", "fb923c"),
        ("b45309", "fbbf24"),
        ("be185d", "f472b6"),
        ("0f766e", "2dd4bf"),
        ("4d7c0f", "a3e635"),
        ("9f1239", "fda4af"),
    ]

    def __init__(
        self,
        paths: Optional[RoadmapPaths] = None,
        text: Optional[TicketText] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader of the phase pages.

        Args:
            paths (Optional[RoadmapPaths]): Where the roadmap is. Defaults to the environment's repository.
            text (Optional[TicketText]): The reading of tickets and cells.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.paths = paths if paths else RoadmapPaths()
        self.text = text if text else TicketText()

    ############################
    # Publicly Exposed Methods #
    ############################

    def phase_pages(self, roadmap: Optional[Path] = None) -> List[Tuple[int, str]]:
        """Return the phase number and the file name of every phase page, in phase order.

        Args:
            roadmap (Optional[Path]): The folder of the pages. Defaults to the roadmap's own.

        Returns:
            List[Tuple[int, str]]: One pair per page, sorted.
        """
        folder = roadmap if roadmap else self.paths.roadmap
        found = []
        for path in folder.glob(self.PHASE_GLOB):
            match = self.PHASE_PAGE.match(path.name)
            if match:
                found.append((int(match.group(1)), path.name))
        self.logger.debug("Found %d phase pages in %s.", len(found), folder)
        return sorted(found)

    def phase_colour(self, number: int) -> Tuple[str, str]:
        """Return the light and dark colour of a phase: the palette's, cycled past its end.

        Args:
            number (int): The phase number.

        Returns:
            Tuple[str, str]: The light and the dark colour, without ``#``.
        """
        return self.PHASE_COLOURS[number % len(self.PHASE_COLOURS)]

    def phases(self) -> List[Dict[str, str]]:
        """Return every phase of the roadmap: its number, ID, name, page, note and dates.

        Returns:
            List[Dict[str, str]]: One dictionary per phase, in phase order.

        Raises:
            SERoadmapMismatchError: When a page's title does not read ``# 🛣️ P<n>: <name>`` for its own number.
        """
        readme = self.paths.roadmap / "README.md"
        dates = {
            int(m.group(1)): (m.group(2), m.group(3))
            for m in self.PHASE_DATES.finditer(readme.read_text(encoding="utf-8") if readme.is_file() else "")
        }
        found = []
        for number, page in self.phase_pages():
            text = (self.paths.roadmap / page).read_text(encoding="utf-8")
            title = self.PHASE_TITLE.search(text)
            if not title or int(title.group(1)) != number:
                self.logger.error("The title of %s does not name P%d.", page, number)
                raise SERoadmapMismatchError(
                    f"{self.paths.ROADMAP_PATH}/{page}: its title must read '# 🛣️ P{number}: <name>'."
                )
            note = re.search(r"^> \[!NOTE\]\n> (.+)$", text, re.MULTILINE)
            start, end = dates.get(number, ("", ""))
            found.append(
                {
                    "number": str(number),
                    "id": f"P{number}",
                    "name": title.group(2).strip(),
                    "page": page,
                    "note": note.group(1) if note else "",
                    "start": start,
                    "end": end,
                }
            )
        return found

    def roadmap_rows(self) -> Dict[str, Dict[str, str]]:
        """Return each ticket's phase, sprint and title, read from the phase pages.

        Returns:
            Dict[str, Dict[str, str]]: For each ticket ID, its ``phase``, ``sprint`` and ``title``.
        """
        self.logger.debug("Returning each ticket's phase, sprint and title, read from the phase pages.")
        rows: Dict[str, Dict[str, str]] = {}
        for phase, name in self.phase_pages():
            lines = (self.paths.roadmap / name).read_text(encoding="utf-8").splitlines()
            sprint_of: Dict[str, str] = {}
            for line in lines:
                row = self.text.cells(line) if line.startswith("|") else []
                match = re.match(r"^\[?(S\d+)", row[0]) if row else None
                if match and len(row) > 2 and self.text.TICKET_ID.search(row[2]):
                    for ticket in self.text.expand(row[2]):
                        sprint_of.setdefault(ticket, match.group(1))
            for line in lines:
                row = self.text.cells(line) if line.startswith("|") else []
                match = re.match(r"^\**\[?(T(\d+)\.\d+)\]?(?:\(#[^)]+\))?\**\s*(.*)$", row[0]) if row else None
                if not match or int(match.group(2)) != phase or match.group(1) in rows:
                    continue
                if len(row) >= 5 and re.match(r"^S\d+$", row[1]):
                    rows[match.group(1)] = {"phase": str(phase), "sprint": row[1], "title": self.text.short(row[3])}
                else:
                    title = match.group(3) or row[1]
                    rows[match.group(1)] = {
                        "phase": str(phase),
                        "sprint": sprint_of.get(match.group(1), ""),
                        "title": self.text.short(title),
                    }
        return rows

    def roadmap_span(self, found: List[Dict[str, str]]) -> Optional[JsonTypes.Object]:
        """Return the length in months and the last day of the roadmap's own plan, from the phases' dates.

        Args:
            found (List[Dict[str, str]]): The phases, as ``phases`` returns them.

        Returns:
            Optional[JsonTypes.Object]: The ``months`` and the ``end``, or ``None`` when no phase has dates.
        """
        self.logger.debug(
            "Returning the length in months and the last day of the roadmap's own plan, from the phases' dates."
        )
        starts = [p["start"] for p in found if p["start"]]
        ends = [p["end"] for p in found if p["end"]]
        if not starts or not ends:
            return None
        first, last = dt.date.fromisoformat(min(starts)), dt.date.fromisoformat(max(ends))
        return {"months": round((last - first).days / 30.44), "end": last.isoformat()}

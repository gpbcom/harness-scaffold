from __future__ import annotations

# Standard library imports
import json
from difflib import get_close_matches
from json import JSONDecodeError
from logging import Logger, getLogger
from pathlib import Path
from re import Pattern
from re import compile as compile_pattern
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.module.ticket.exception import SETicketRoadmapUnreadable, SETicketUnknown


class Roadmap:
    """The ticket rows of the phase pages of the roadmap, with their prerequisites from the ticket graph.

    Attributes:
        PHASES_FOLDER (ClassVar[str]): The folder of the phase pages, relative to the root.
        GRAPH_FILE (ClassVar[str]): The ticket graph, relative to ``PHASES_FOLDER``.
        NEAREST_MAX (ClassVar[int]): The most IDs suggested for an unknown ticket.
        CELL_SPLIT (ClassVar[Pattern[str]]): A table cell separator, the ``|`` that is not escaped.
        TICKET_CELL (ClassVar[Pattern[str]]): The first cell of a ticket row: its ID, a space and its title.
        EPIC_ID (ClassVar[Pattern[str]]): The first cell of an epic row.
        EPIC_TICKETS (ClassVar[Pattern[str]]): A ticket ID, or an ``X to Y`` range, in the tickets cell of an epic.
        SPRINT_HEADING (ClassVar[Pattern[str]]): The heading of a sprint, its number captured.
        LINK (ClassVar[Pattern[str]]): A Markdown link, its label captured.
        ICON (ClassVar[Pattern[str]]): The icon before a phase title.
        ID_PARTS (ClassVar[Pattern[str]]): The phase prefix and the number of a ticket ID.
        EPIC_CELLS (ClassVar[int]): The cells of an epic row.
        TICKET_CELLS (ClassVar[int]): The cells of a ticket row.
        root (Path): The project root.
        text_file (TextFile): The reader of the pages.
        logger (Logger): The logger of the roadmap.

    Notes:
        - The pages are read at each question, so a change of a page is seen at once.
    """

    PHASES_FOLDER: ClassVar[str] = "docs/specs/00-vision/roadmap/phases"
    GRAPH_FILE: ClassVar[str] = "gantt/ticket-graph.json"
    NEAREST_MAX: ClassVar[int] = 3
    CELL_SPLIT: ClassVar[Pattern[str]] = compile_pattern(r"(?<!\\)\|")
    TICKET_CELL: ClassVar[Pattern[str]] = compile_pattern(r"^(T\d+\.\d{2}) (.+)$")
    EPIC_ID: ClassVar[Pattern[str]] = compile_pattern(r"^E\d+\.\d+$")
    EPIC_TICKETS: ClassVar[Pattern[str]] = compile_pattern(r"(T\d+\.\d{2})(?: to (T\d+\.\d{2}))?")
    SPRINT_HEADING: ClassVar[Pattern[str]] = compile_pattern(r'^###\s+<a id="s\d+"></a>(S\d+)\b')
    LINK: ClassVar[Pattern[str]] = compile_pattern(r"\[([^\]]*)\]\([^)\s]*\)")
    ICON: ClassVar[Pattern[str]] = compile_pattern(r"^[^\w]+")
    ID_PARTS: ClassVar[Pattern[str]] = compile_pattern(r"^(T\d+\.)(\d+)$")
    EPIC_CELLS: ClassVar[int] = 6
    TICKET_CELLS: ClassVar[int] = 4

    def __init__(self, root: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the roadmap reader.

        Args:
            root (Path): The project root.
            text_file (Optional[TextFile]): The reader to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.text_file = text_file if text_file else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _pages(self) -> List[Path]:
        """List the phase pages.

        Returns:
            List[Path]: The pages, sorted.

        Raises:
            SETicketRoadmapUnreadable: If the phases folder is missing or holds no page.
        """
        folder = self.root / self.PHASES_FOLDER
        pages = sorted(folder.glob("*.md")) if folder.is_dir() else []
        if not pages:
            self.logger.error("No phase page in %s.", self.PHASES_FOLDER)
            raise SETicketRoadmapUnreadable(
                f"No phase page in {self.PHASES_FOLDER}.",
                "Run the command at the root of a project that holds the roadmap.",
            )
        self.logger.debug("Found %d phase pages.", len(pages))
        return pages

    def _cells(self, line: str, count: int) -> List[str]:
        """Split a table line into its cells, with links replaced by their labels.

        Args:
            line (str): One line of a page.
            count (int): The number of cells wanted.

        Returns:
            List[str]: The cells, or an empty list when the line is no table line of that many cells.
        """
        text = line.strip()
        if not (text.startswith("|") and text.endswith("|")):
            return []
        cells = self.CELL_SPLIT.split(text)[1:-1]
        if len(cells) != count:
            self.logger.debug("Skipped a table line of %d cells.", len(cells))
            return []
        return [self.LINK.sub(r"\1", cell.strip()).replace("\\|", "|") for cell in cells]

    def _expand(self, cell: str) -> List[str]:
        """Expand the IDs and the ``X to Y`` ranges of an epic's tickets cell.

        Args:
            cell (str): The tickets cell.

        Returns:
            List[str]: The IDs, a range kept inside one phase.
        """
        found: List[str] = []
        for first, last in self.EPIC_TICKETS.findall(cell):
            start = self.ID_PARTS.match(first)
            end = self.ID_PARTS.match(last) if last else None
            if start and end and start.group(1) == end.group(1):
                numbers = range(int(start.group(2)), int(end.group(2)) + 1)
                found.extend(f"{start.group(1)}{number:02d}" for number in numbers)
            else:
                found.append(first)
                if last:
                    found.append(last)
        self.logger.debug("Expanded a tickets cell into %d IDs.", len(found))
        return found

    def _epics(self, lines: List[str]) -> Dict[str, str]:
        """Read the epic table of a page.

        Args:
            lines (List[str]): The lines of the page.

        Returns:
            Dict[str, str]: The epic of each ticket ID, as ``E5.2 Tickets``.
        """
        epics: Dict[str, str] = {}
        for line in lines:
            cells = self._cells(line, self.EPIC_CELLS)
            if cells and self.EPIC_ID.match(cells[0]):
                for ticket_id in self._expand(cells[4]):
                    epics.setdefault(ticket_id, f"{cells[0]} {cells[1]}")
        self.logger.debug("Read epics for %d tickets.", len(epics))
        return epics

    def _phase_title(self, lines: List[str]) -> str:
        """Read the title of a page, its H1 without its icon.

        Args:
            lines (List[str]): The lines of the page.

        Returns:
            str: The title, or an empty text when the page has no H1.
        """
        for line in lines:
            if line.startswith("# "):
                self.logger.debug("Found the phase title.")
                return self.ICON.sub("", line[2:].strip())
        self.logger.debug("The page has no title.")
        return ""

    def _rows(self, page: Path) -> Dict[str, Dict[str, str]]:
        """Read the ticket rows of one phase page, without their prerequisites.

        Args:
            page (Path): The phase page.

        Returns:
            Dict[str, Dict[str, str]]: The fields of each row, by ticket ID.

        Raises:
            SETicketRoadmapUnreadable: If the page cannot be read.
        """
        try:
            lines = self.text_file.read(page).split(self.text_file.LINE_END)
        except SETextFileUnreadable as error:
            self.logger.error("Cannot read the phase page %s.", page.name)
            raise SETicketRoadmapUnreadable(
                f"Cannot read the phase page {page.name}.", "Check that it is a file in UTF-8."
            ) from error
        title = self._phase_title(lines)
        epics = self._epics(lines)
        relative = page.relative_to(self.root).as_posix()
        sprint = ""
        rows: Dict[str, Dict[str, str]] = {}
        for line in lines:
            heading = self.SPRINT_HEADING.match(line)
            if heading:
                sprint = heading.group(1)
                continue
            cells = self._cells(line, self.TICKET_CELLS)
            head = self.TICKET_CELL.match(cells[0]) if cells else None
            if head and sprint:
                epic = epics.get(head.group(1))
                rows[head.group(1)] = {
                    "id": head.group(1),
                    "title": head.group(2),
                    "phase_title": title,
                    "phase_page": relative,
                    "sprint": sprint,
                    "delivers": cells[1],
                    "where": cells[2],
                    "done_when": cells[3],
                }
                if epic:
                    rows[head.group(1)]["epic"] = epic
        self.logger.debug("Read %d ticket rows in %s.", len(rows), relative)
        return rows

    def _all_rows(self) -> Dict[str, Dict[str, str]]:
        """Read the ticket rows of every phase page.

        Returns:
            Dict[str, Dict[str, str]]: The fields of each row, by ticket ID.
        """
        rows: Dict[str, Dict[str, str]] = {}
        for page in self._pages():
            rows.update(self._rows(page))
        self.logger.debug("Read %d ticket rows in all.", len(rows))
        return rows

    def _order(self, ticket_id: str) -> Tuple[int, int]:
        """Give the sort key of a ticket ID.

        Args:
            ticket_id (str): The ticket ID, as ``T5.06``.

        Returns:
            Tuple[int, int]: The phase number and the ticket number, as integers.
        """
        phase, number = ticket_id[1:].split(".")
        self.logger.debug("Sorting %s as phase %s, number %s.", ticket_id, phase, number)
        return int(phase), int(number)

    def _entries(self) -> Dict[str, JsonValue]:
        """Load the ticket graph and give its entries.

        Returns:
            Dict[str, JsonValue]: The entry of each ticket, by ticket ID, empty when the graph holds no ``tickets`` map.

        Raises:
            SETicketRoadmapUnreadable: If the graph is missing or not JSON.
        """
        path = self.root / self.PHASES_FOLDER / self.GRAPH_FILE
        try:
            data = json.loads(self.text_file.read(path))
        except (SETextFileUnreadable, JSONDecodeError) as error:
            self.logger.error("Cannot read the ticket graph %s.", self.GRAPH_FILE)
            raise SETicketRoadmapUnreadable(
                f"Cannot read the ticket graph {self.GRAPH_FILE}.",
                f"Check {self.GRAPH_FILE} in {self.PHASES_FOLDER}.",
            ) from error
        tickets = data.get("tickets") if isinstance(data, dict) else None
        entries = tickets if isinstance(tickets, dict) else {}
        self.logger.debug("Loaded %d entries of the ticket graph.", len(entries))
        return entries

    def _graph(self) -> Dict[str, List[str]]:
        """Read the ticket graph once.

        Returns:
            Dict[str, List[str]]: The prerequisites of each ticket that has a valid entry, by ticket ID.

        Raises:
            SETicketRoadmapUnreadable: If the graph is missing or malformed.
        """
        graph: Dict[str, List[str]] = {}
        for ticket_id, entry in self._entries().items():
            deps = entry.get("deps") if isinstance(entry, dict) else None
            if isinstance(deps, list) and all(isinstance(item, str) for item in deps):
                graph[str(ticket_id)] = [str(item) for item in deps]
        self.logger.debug("Read %d tickets in the ticket graph.", len(graph))
        return graph

    def _prerequisites(self, ticket_id: str, graph: Optional[Dict[str, List[str]]] = None) -> List[str]:
        """Read the prerequisites of a ticket from the ticket graph.

        Args:
            ticket_id (str): The ticket ID.
            graph (Optional[Dict[str, List[str]]]): The graph already read, read now when ``None``.

        Returns:
            List[str]: The IDs the ticket depends on.

        Raises:
            SETicketRoadmapUnreadable: If the graph is missing, malformed or does not hold the ticket.
        """
        known = graph if graph is not None else self._graph()
        deps = known.get(ticket_id)
        if deps is None:
            self.logger.error("The ticket graph holds no valid entry for %s.", ticket_id)
            raise SETicketRoadmapUnreadable(
                f"The ticket graph holds no valid entry for {ticket_id}.",
                f"Check {self.GRAPH_FILE} in {self.PHASES_FOLDER}.",
            )
        self.logger.debug("%s has %d prerequisites.", ticket_id, len(deps))
        return list(deps)

    ############################
    # Publicly Exposed Methods #
    ############################

    def ids(self) -> List[str]:
        """List the IDs that have a row in a phase page.

        Returns:
            List[str]: The IDs, sorted.
        """
        return sorted(self._all_rows())

    def find(self, ticket_id: str) -> RoadmapTicketRow:
        """Read the row of one ticket, with its prerequisites.

        Args:
            ticket_id (str): The ticket ID, as ``T5.06``.

        Returns:
            RoadmapTicketRow: The row.

        Raises:
            SETicketUnknown: If no phase page holds a row for the ticket.
        """
        rows = self._all_rows()
        fields = rows.get(ticket_id)
        if fields is None:
            nearest = get_close_matches(ticket_id, sorted(rows), n=self.NEAREST_MAX)
            action = f"Did you mean {', '.join(nearest)}?" if nearest else "Check the ID against the phase pages."
            self.logger.error("Unknown ticket %s.", ticket_id)
            raise SETicketUnknown(f"Unknown ticket {ticket_id}.", action)
        self.logger.info("Found the row of %s.", ticket_id)
        return RoadmapTicketRow(**fields, prerequisites=self._prerequisites(ticket_id))

    def size(self, ticket_id: str) -> Optional[str]:
        """Read the size of a ticket from the ticket graph.

        Args:
            ticket_id (str): The ticket ID, as ``T5.06``.

        Returns:
            Optional[str]: The size, stripped, or ``None`` when the graph holds no entry or no text size for the ticket.

        Raises:
            SETicketRoadmapUnreadable: If the graph is missing or not JSON.
        """
        entry = self._entries().get(ticket_id)
        size = entry.get("size") if isinstance(entry, dict) else None
        found = size.strip() if isinstance(size, str) else ""
        if not found:
            self.logger.debug("The ticket graph holds no size for %s.", ticket_id)
            return None
        self.logger.debug("%s has size %s.", ticket_id, found)
        return found

    def rows(self) -> List[RoadmapTicketRow]:
        """Read every ticket row, with its prerequisites, the graph read once.

        Returns:
            List[RoadmapTicketRow]: The rows, sorted by phase number then ticket number.

        Raises:
            SETicketRoadmapUnreadable: If no page, a page or the graph cannot be read, or the graph holds no
                valid entry for a row.
        """
        fields = self._all_rows()
        graph = self._graph()
        ordered = sorted(fields, key=self._order)
        result = [RoadmapTicketRow(**fields[item], prerequisites=self._prerequisites(item, graph)) for item in ordered]
        self.logger.info("Read %d ticket rows with their prerequisites.", len(result))
        return result

from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.markdown.markdown_section_parser import MarkdownSectionParser
from bootstrap_harness.specs.spec_id_parser import SpecIdParser
from bootstrap_harness.tickets.ticket_links import TicketLinks


class TicketScreens:
    """The screens a ticket that changes a front end lists under "Screens touched" (TKT-21).

    Attributes:
        SECTION (str): The heading of the section that lists the screens.
        GRAPH (Path): The ticket graph, relative to the root, which gives each ticket its area.
        SCREEN_PAGE (re.Pattern[str]): The path of a screen page, relative to the root.
        NO_SCREEN (re.Pattern[str]): The line that says why a ticket builds no screen.
        FRONT_END (re.Pattern[str]): An area under ``frontend/``.
        links (TicketLinks): Reads the links of the section.
        sections (MarkdownSectionParser): Cuts a ``TICKET.md`` into its sections.
        parser (SpecIdParser): Reads the ID of a screen page from its file name.
        logger (Logger): Logger instance.

    Notes:
        - Links are relative to ``docs/tickets/<ID>/``, so the ticket's own ID does not change where they lead, and
          the screens are read the same way for any ticket.
        - A ticket that the graph does not know, or a repository without the graph, changes no front end.
    """

    SECTION: ClassVar[str] = "Screens touched"
    GRAPH: ClassVar[Path] = Path("docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json")
    SCREEN_PAGE: ClassVar[re.Pattern[str]] = re.compile(
        r"^docs/specs/(?:02-functional|03-technical|08-sectors)/(f|t|sc)0*(\d+)-[^/]+/screens/(?:[^/]+/)*"
        r"s-\1(?:0*)\2-[a-z]?\d{2}-[^/]+\.md$"
    )
    NO_SCREEN: ClassVar[re.Pattern[str]] = re.compile(r"^- ➖ No screen: \S.{9,}$", re.MULTILINE)
    FRONT_END: ClassVar[re.Pattern[str]] = re.compile(r"(?<![\w./-])frontend/")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader of the screens.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.links = TicketLinks()
        self.sections = MarkdownSectionParser()
        self.parser = SpecIdParser()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def screen_id(self, logical: str) -> Optional[str]:
        """Return the screen ID of a path relative to the root.

        Args:
            logical (str): The path, with forward slashes.

        Returns:
            Optional[str]: The screen ID (``S-F6-01``), or ``None`` when the path is no screen page.
        """
        return self.parser.id_of(Path(logical)) if self.SCREEN_PAGE.match(logical) else None

    def screens_of(self, body: str) -> List[str]:
        """Return the screen IDs a "Screens touched" section links to, once each, in order.

        Args:
            body (str): The body of the section.

        Returns:
            List[str]: The screen IDs (``S-F6-01``).
        """
        self.logger.debug("Screens of.")
        found: List[str] = []
        for _, target in self.links.links(self.sections.without_comments(body)):
            if self.links.is_external(target):
                continue
            path, _ = self.links.split_target(target)
            spec = self.screen_id(self.links.logical_target("ID", path))
            if spec and spec not in found:
                found.append(spec)
        return found

    def has_no_screen_reason(self, body: str) -> bool:
        """Tell whether a "Screens touched" section says why the ticket shows no screen.

        Args:
            body (str): The body of the section.

        Returns:
            bool: ``True`` when it holds a ``- ➖ No screen: <why>`` line.
        """
        return bool(self.NO_SCREEN.search(self.sections.without_comments(body)))

    def touches_front_end(self, ticket_id: str, root: Path) -> bool:
        """Tell whether the ticket graph gives a ticket an area under ``frontend/``.

        Args:
            ticket_id (str): The ticket.
            root (Path): The root of the repository.

        Returns:
            bool: ``True`` when the ticket changes a front end.
        """
        path = root / self.GRAPH
        if not path.is_file():
            self.logger.debug("No ticket graph at %s: %s changes no front end.", path, ticket_id)
            return False
        info = json.loads(path.read_text(encoding="utf-8")).get("tickets", {}).get(ticket_id, {})
        return bool(self.FRONT_END.search(str(info.get("area", ""))))

    def screens_section(self, text: str) -> str:
        """Return the body of the "Screens touched" section of a ``TICKET.md``.

        Args:
            text (str): The ``TICKET.md``.

        Returns:
            str: The body, empty when the section is missing.
        """
        return self.sections.parse(text).bodies.get(self.SECTION, "")

    def check_front_end(self, bodies: Dict[str, str], ticket_id: str, root: Path) -> List[str]:
        """Check that a ticket that changes a front end lists its screens, or says why it shows none.

        Args:
            bodies (Dict[str, str]): The body of each section of the ``TICKET.md``.
            ticket_id (str): The ticket.
            root (Path): The root of the repository.

        Returns:
            List[str]: The problem found, or nothing.
        """
        body = bodies.get(self.SECTION, "")
        if not self.touches_front_end(ticket_id, root) or self.screens_of(body) or self.has_no_screen_reason(body):
            return []
        self.logger.debug("%s changes a front end and lists no screen.", ticket_id)
        return [
            (
                "the ticket changes a front end: 'Screens touched' must link the page of every screen it builds "
                "(docs/specs/02-functional/fNN-*/screens/**/s-f<n>-MM-*.md, its S-F<n>-MM in the link text), or say "
                "'- ➖ No screen: <why>' (TKT-21)."
            )
        ]

from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.markdown.markdown_anchors import MarkdownAnchors
from bootstrap_harness.markdown.markdown_heading_words import MarkdownHeadingWords
from bootstrap_harness.markdown.markdown_section_parser import MarkdownSectionParser
from bootstrap_harness.specs.spec_id_index import SpecIdIndex
from bootstrap_harness.specs.spec_id_parser import SpecIdParser
from bootstrap_harness.tickets.ticket_links import TicketLinks
from bootstrap_harness.tickets.ticket_screens import TicketScreens


class TicketChecker:
    """The check of one ``TICKET.md`` against its template and the specifications (TKT-2, TKT-21).

    Attributes:
        STATUSES (Tuple[str, ...]): The status a ticket may have.
        OLD_STATUSES (Tuple[str, ...]): The statuses written before the icons, accepted and never refused (D47).
        HEADINGS (Tuple[str, ...]): The headings of the template, in order.
        OPTIONAL_HEADING (str): The one heading a ticket may add, after the others.
        ROADMAP_KEYS (Tuple[str, ...]): The lines the Roadmap section holds.
        SPECS (str): The folder of the specifications.
        ROADMAP (str): The folder of the phase pages.
        BUDGETS (str): The folder of the non-functional budgets.
        TECHNICAL (Tuple[str, ...]): The folders a technical page lies in.
        EM_DASH (str): The dash no document of the repository uses.
        PLACEHOLDER (re.Pattern[str]): A placeholder of the template left in the ticket.
        CRITERION (re.Pattern[str]): A numbered acceptance criterion.
        CRITERION_WORDS (Tuple[str, ...]): The words every criterion writes in bold.
        root (Path): The root of the repository.
        links (TicketLinks): Reads the links of the ticket.
        anchors (MarkdownAnchors): Reads the anchors of the pages it links.
        sections (MarkdownSectionParser): Cuts the ticket into its sections.
        words (MarkdownHeadingWords): Reads a heading by its words, without its icon.
        parser (SpecIdParser): Reads the ID of a specification page from its file name.
        index (SpecIdIndex): Finds the page of each specification ID.
        screens (TicketScreens): Checks the screens of a front-end ticket.
        logger (Logger): Logger instance.

    Notes:
        - Every problem is a sentence prefixed with the path of the ticket, so that the command prints them as they
          are and the workflow sends them back to the ticket-writer.
        - **A ticket states nothing the specifications do not state (TKT-8)**: every specification ID it writes must
          be the ID of a page, and every link to a specification page must show that page's ID.
        - Comments are removed before the links and IDs are read, so that the template's instructions never count.
    """

    STATUSES: ClassVar[Tuple[str, ...]] = ("📋 Planned", "🔄 In progress", "✅ Done")
    OLD_STATUSES: ClassVar[Tuple[str, ...]] = ("🟡 Planned", "🔵 In progress")
    HEADINGS: ClassVar[Tuple[str, ...]] = (
        "Roadmap",
        "What it delivers",
        "Features, use cases and business rules",
        "Technical pages it builds on",
        "Screens touched",
        "Budgets touched",
        "Acceptance criteria",
        "Out of scope",
    )
    OPTIONAL_HEADING: ClassVar[str] = "Assumptions"
    ROADMAP_KEYS: ClassVar[Tuple[str, ...]] = ("Ticket", "Phase", "Sprint", "Epic")
    SPECS: ClassVar[str] = "docs/specs/"
    ROADMAP: ClassVar[str] = "docs/specs/00-vision/roadmap/phases/"
    BUDGETS: ClassVar[str] = "docs/specs/05-non-functional/"
    TECHNICAL: ClassVar[Tuple[str, ...]] = ("docs/technical/", "docs/specs/03-technical/")
    EM_DASH: ClassVar[str] = "—"
    PLACEHOLDER: ClassVar[re.Pattern[str]] = re.compile(r"\{\{[^}]*\}?\}?")
    CRITERION: ClassVar[re.Pattern[str]] = re.compile(r"^(\d+)\.\s(.*)$")
    CRITERION_WORDS: ClassVar[Tuple[str, ...]] = ("Given", "when", "then")

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the check of the tickets of one repository.

        Args:
            root (Path): The root of the repository.
            logger (Optional[Logger]): Logger instance.
        """
        self.root = root
        self.links = TicketLinks()
        self.anchors = MarkdownAnchors()
        self.sections = MarkdownSectionParser()
        self.words = MarkdownHeadingWords()
        self.parser = SpecIdParser()
        self.index = SpecIdIndex(root)
        self.screens = TicketScreens()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _check_head(self, text: str, ticket_id: str) -> List[str]:
        """Check the title and the status line.

        Args:
            text (str): The ticket.
            ticket_id (str): Its ID.

        Returns:
            List[str]: The problems found.
        """
        self.logger.debug("Check head: ticket_id %s.", ticket_id)
        problems: List[str] = []
        lines = self.sections.without_comments(text).strip().splitlines()
        first = lines[0] if lines else ""
        match = re.match(rf"^{re.escape(ticket_id)}: (.+)$", self.words.words(first))
        if self.words.level(first) != 1 or not match or not match.group(1).strip():
            problems.append(f"the first line must be '# {ticket_id}: <title>': {first!r}.")
        status = re.search(r"^\*\*Status:\*\* (.*)$", text, re.MULTILINE)
        if not status:
            problems.append("missing the '**Status:**' line.")
        elif status.group(1).strip() not in (*self.STATUSES, *self.OLD_STATUSES):
            problems.append(f"unknown status: {status.group(1).strip()!r}. Use one of {', '.join(self.STATUSES)}.")
        return problems

    def _check_headings(self, headings: List[str]) -> List[str]:
        """Check that the headings are the template's, in order.

        Args:
            headings (List[str]): The words of the ``## `` headings of the ticket, in order.

        Returns:
            List[str]: The problems found.
        """
        self.logger.debug("Check headings: %d headings.", len(headings))
        problems: List[str] = []
        allowed = (*self.HEADINGS, self.OPTIONAL_HEADING)
        for heading in self.HEADINGS:
            if heading not in headings:
                problems.append(f"missing heading: {heading!r}.")
        for heading in headings:
            if heading not in allowed:
                problems.append(f"unknown heading: {heading!r}.")
        known = [h for h in headings if h in allowed]
        wanted = [h for h in allowed if h in known]
        for found, expected in zip(known, wanted, strict=False):
            if found != expected:
                problems.append(f"heading out of order: {found!r}, expected {expected!r} here.")
        return problems

    def _check_roadmap(self, body: str, ticket_id: str) -> List[str]:
        """Check the Roadmap section, and that the roadmap page it links holds the ticket.

        Args:
            body (str): The body of the Roadmap section.
            ticket_id (str): The ticket.

        Returns:
            List[str]: The problems found.
        """
        self.logger.debug("Check roadmap: ticket_id %s.", ticket_id)
        problems: List[str] = []
        lines: Dict[str, str] = {}
        for key in self.ROADMAP_KEYS:
            found = re.search(rf"^- \*\*{key}:\*\*(.*)$", body, re.MULTILINE)
            if found:
                lines[key] = found.group(1)
            else:
                problems.append(f"the Roadmap section has no '- **{key}:**' line: {key!r}.")
        link = self.links.LINK.search(lines.get("Ticket", ""))
        if "Ticket" in lines and not link:
            problems.append(f"the Ticket line has no link: {lines['Ticket'].strip()!r}.")
        if link:
            path, _ = self.links.split_target(link.group(2))
            logical = self.links.logical_target(ticket_id, path)
            page = self.root / logical
            if not logical.startswith(self.ROADMAP):
                problems.append(f"the Ticket link must target a page under {self.ROADMAP}: {link.group(2)!r}.")
            elif page.is_file() and ticket_id not in page.read_text(encoding="utf-8"):
                problems.append(f"the roadmap page {link.group(2)!r} does not contain {ticket_id}.")
        return problems

    def _check_ids(self, text: str) -> List[str]:
        """Check that every specification ID is the ID of an existing page of ``docs/specs/``.

        Args:
            text (str): The ticket.

        Returns:
            List[str]: The problems found.
        """
        self.logger.debug("Check ids.")
        problems: List[str] = []
        found = {match.group(0) for match in self.parser.SPEC_ID.finditer(self.sections.without_comments(text))}
        for spec_id in sorted(found):
            if self.index.resolve(spec_id) is None:
                problems.append(f"unknown {spec_id}: no page of docs/specs/ carries this ID in its file name.")
        return problems

    def _check_links(self, text: str, ticket_id: str) -> List[str]:
        """Check that every relative link resolves and that a link to a specification page shows the page's ID.

        Args:
            text (str): The ticket.
            ticket_id (str): Its ID.

        Returns:
            List[str]: The problems found.
        """
        self.logger.debug("Check links: ticket_id %s.", ticket_id)
        problems: List[str] = []
        for label, target in self.links.links(self.sections.without_comments(text)):
            if self.links.is_external(target):
                continue
            path, anchor = self.links.split_target(target)
            logical = self.links.logical_target(ticket_id, path) if path else f"docs/tickets/{ticket_id}/TICKET.md"
            page = self.root / logical
            if not page.is_file():
                problems.append(f"broken link, the file does not exist: {target!r}.")
            elif anchor and page.suffix == ".md" and anchor not in self.anchors.anchors_of(page):
                problems.append(f"broken link, the anchor does not exist: {target!r}, anchor {anchor!r}.")
            spec = self.parser.id_of(Path(path)) if path and logical.startswith(self.SPECS) else None
            if spec and not re.search(rf"(?<![\w-]){re.escape(spec)}(?![\w-])", label):
                problems.append(f"the link text {label!r} must show the ID {spec} of {target!r}.")
        return problems

    def _check_technical(self, bodies: Dict[str, str], ticket_id: str) -> List[str]:
        """Check that the technical pages a ticket builds on are design or technical capability pages.

        Args:
            bodies (Dict[str, str]): The body of each section.
            ticket_id (str): The ticket.

        Returns:
            List[str]: The problems found.
        """
        self.logger.debug("Check technical: %d bodies, ticket_id %s.", len(bodies), ticket_id)
        problems: List[str] = []
        for _, target in self.links.links(bodies.get("Technical pages it builds on", "")):
            if self.links.is_external(target):
                continue
            logical = self.links.logical_target(ticket_id, self.links.split_target(target)[0])
            if not logical.startswith(self.TECHNICAL):
                problems.append(f"a technical page link must target {' or '.join(self.TECHNICAL)}: {target!r}.")
        return problems

    def _check_touched(self, bodies: Dict[str, str], ticket_id: str) -> List[str]:
        """Check the Screens touched and Budgets touched sections.

        Args:
            bodies (Dict[str, str]): The body of each section.
            ticket_id (str): The ticket.

        Returns:
            List[str]: The problems found.
        """
        self.logger.debug("Check touched: %d bodies, ticket_id %s.", len(bodies), ticket_id)
        problems: List[str] = []
        for heading in ("Screens touched", "Budgets touched"):
            body = bodies.get(heading)
            if body is None:
                continue
            if not body.strip():
                problems.append(f"the section {heading!r} is empty.")
            for _, target in self.links.links(body):
                if self.links.is_external(target):
                    continue
                logical = self.links.logical_target(ticket_id, self.links.split_target(target)[0])
                if heading == "Budgets touched":
                    if not (logical.startswith(self.BUDGETS) and logical.endswith(".md")):
                        problems.append(f"a budget link must target a page under {self.BUDGETS}: {target!r}.")
                elif self.screens.screen_id(logical) is None:
                    problems.append(
                        f"a screen link must target a screen page, "
                        f"docs/specs/02-functional/fNN-*/screens/**/s-f<n>-MM-*.md: {target!r}."
                    )
        return problems

    def _check_criteria(self, bodies: Dict[str, str]) -> List[str]:
        """Check that the acceptance criteria are numbered and written Given, when, then.

        Args:
            bodies (Dict[str, str]): The body of each section.

        Returns:
            List[str]: The problems found.
        """
        self.logger.debug("Check criteria: %d bodies.", len(bodies))
        body = bodies.get("Acceptance criteria")
        if body is None:
            return []
        items: List[Tuple[str, str]] = []
        for line in body.splitlines():
            numbered = self.CRITERION.match(line)
            if numbered:
                items.append((numbered.group(1), numbered.group(2)))
            elif items and line.strip():
                items[-1] = (items[-1][0], f"{items[-1][1]} {line.strip()}")
        if not items:
            return ["'Acceptance criteria' has no numbered criterion."]
        problems: List[str] = []
        for number, content in items:
            for word in self.CRITERION_WORDS:
                if f"**{word}**" not in content:
                    problems.append(f"acceptance criterion {number} lacks '**{word}**'.")
        return problems

    def _check_text(self, text: str) -> List[str]:
        """Check for placeholders and em dashes.

        Args:
            text (str): The ticket.

        Returns:
            List[str]: The problems found.
        """
        self.logger.debug("Check text.")
        problems: List[str] = []
        for placeholder in sorted(set(self.PLACEHOLDER.findall(text))):
            problems.append(f"placeholder left in the ticket: {placeholder!r}.")
        if self.EM_DASH in text:
            problems.append("the ticket has an em dash. Use a comma, a colon or a full stop.")
        return problems

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_ticket(self, ticket_id: str) -> List[str]:
        """Return every problem of one ticket, each prefixed with the path of its ``TICKET.md``.

        Args:
            ticket_id (str): The ticket, such as ``T1.07``.

        Returns:
            List[str]: The problems, in the order of the checks, or nothing when the ticket is valid.
        """
        relative = f"docs/tickets/{ticket_id}/TICKET.md"
        ticket = self.root / relative
        if not ticket.is_file():
            self.logger.debug("%s has no TICKET.md under %s.", ticket_id, self.root)
            return [f"{relative}: the file does not exist: {ticket_id}."]
        text = ticket.read_text(encoding="utf-8")
        sections = self.sections.parse(text)
        headings = [self.words.words(heading) for heading in sections.headings]
        bodies = {self.words.words(heading): body for heading, body in sections.bodies.items()}
        problems = self._check_head(text, ticket_id) + self._check_headings(headings)
        if "Roadmap" in bodies:
            problems += self._check_roadmap(bodies["Roadmap"], ticket_id)
        problems += self._check_ids(text) + self._check_links(text, ticket_id)
        problems += self._check_technical(bodies, ticket_id) + self._check_touched(bodies, ticket_id)
        problems += self.screens.check_front_end(bodies, ticket_id, self.root)
        problems += self._check_criteria(bodies) + self._check_text(text)
        self.logger.info("Checked the ticket %s: %d problems.", ticket_id, len(problems))
        return [f"{relative}: {problem}" for problem in problems]

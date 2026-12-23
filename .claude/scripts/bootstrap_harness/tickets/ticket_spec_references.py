from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set

# First-party imports
from bootstrap_harness.markdown.markdown_anchors import MarkdownAnchors
from bootstrap_harness.specs.spec_id_parser import SpecIdParser
from bootstrap_harness.tickets.icons.icon_list import IconList
from bootstrap_harness.tickets.models.spec_link import SpecLink
from bootstrap_harness.tickets.models.spec_references import SpecReferences


class TicketSpecReferences:
    """The specification links of a ticket, and the 📚 Specifications section they make in its other documents (TKT-2).

    Attributes:
        START (str): The marker that opens the generated section.
        END (str): The marker that closes it.
        LINK (re.Pattern[str]): A Markdown link that is no image, with its text and its target.
        SCHEME (re.Pattern[str]): The start of a target that names a scheme (``https:``, ``mailto:``).
        STATUS_LINE (re.Pattern[str]): The status line of a plan or a ticket, after which the section goes.
        TITLE (re.Pattern[str]): The title of a page, after which the section goes when there is no status line.
        LEADING_ID (re.Pattern[str]): The token a link's text opens with, which may be a specification ID.
        HEADING (str): The words of the section's heading, as the list of icons names them.
        root (Path): The resolved root of the repository.
        specs (Path): The folder of the specifications.
        technical (Path): The folder of the design pages.
        parser (SpecIdParser): Reads the ID of a specification page from its file name.
        anchors (MarkdownAnchors): Reads the anchors of the pages linked.
        icons (IconList): The list of icons of the section's heading and links.
        logger (Logger): Logger instance.

    Notes:
        - A specification page counts when its file name carries an ID (``uc-f06-01-*.md``), or when the link text
          shows one (``UC-F6-01``) and it lies under ``docs/specs/``. Every page of a technical capability
          (``docs/specs/03-technical/``) and of the non-functional requirements (``docs/specs/05-non-functional/``)
          counts, and so does every design page of ``docs/technical/`` but its READMEs.
        - **A ticket that links no specification is not planned**: the specification is written first (TKT-2).
    """

    START: ClassVar[str] = "<!-- ticket:specs -->"
    END: ClassVar[str] = "<!-- /ticket:specs -->"
    LINK: ClassVar[re.Pattern[str]] = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)")
    SCHEME: ClassVar[re.Pattern[str]] = re.compile(r"^[a-z]+:")
    STATUS_LINE: ClassVar[re.Pattern[str]] = re.compile(r"^\*\*(Plan|Status):\*\*.*$", re.MULTILINE)
    TITLE: ClassVar[re.Pattern[str]] = re.compile(r"^# .*$", re.MULTILINE)
    LEADING_ID: ClassVar[re.Pattern[str]] = re.compile(r"[A-Z]+(?:[-.]?[A-Z0-9]+)*(?![A-Za-z0-9])")
    HEADING: ClassVar[str] = "Specifications"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the reader of the specification links of one repository.

        Args:
            root (Path): The root of the repository.
            logger (Optional[Logger]): Logger instance.
        """
        self.root = root.resolve()
        self.specs = self.root / "docs" / "specs"
        self.technical = self.root / "docs" / "technical"
        self.parser = SpecIdParser()
        self.anchors = MarkdownAnchors()
        self.icons = IconList(self.root)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _bare(self, text: str) -> str:
        """Return a link's text without a leading icon of the list.

        Args:
            text (str): The text of the link.

        Returns:
            str: The text after the icon, or the text itself when no icon of the list opens it.

        Notes:
            - Runs for every event: its outcome is logged by ``references`` and ``section``.
        """
        found = [icon for icon in self.icons.every_icon() if text.startswith(icon)]
        return text[len(max(found, key=len)) :].lstrip() if found else text

    def _item(self, link: SpecLink) -> str:
        """Return the listed item of one link, with the icon of its kind.

        Args:
            link (SpecLink): The link.

        Returns:
            str: The item, without an icon when the list names no kind for the ID the text opens with.

        Notes:
            - Runs for every event: its outcome is logged by ``section``.
        """
        text = self._bare(link.text)
        spec_id = self.LEADING_ID.match(text)
        entry = self.icons.for_kind(spec_id.group(0)) if spec_id else None
        return f"- [{entry.icon} {text}]({link.href})" if entry else f"- [{text}]({link.href})"

    ############################
    # Publicly Exposed Methods #
    ############################

    def spec_kind(self, target: Path, text: str) -> Optional[str]:
        """Return what a link refers to.

        Args:
            target (Path): The resolved page the link leads to.
            text (str): The text of the link.

        Returns:
            Optional[str]: A specification ID, ``technical``, ``non-functional``, or ``None`` for any other page.
        """
        self.logger.debug("Spec kind: target %s.", target)
        if target.suffix != ".md":
            return None
        found = self.parser.SPEC_ID.search(text)
        if target.is_relative_to(self.specs) and (self.parser.id_of(target) or found):
            return self.parser.id_of(target) or (found.group(0) if found else None)
        if target.is_relative_to(self.specs / "03-technical") and target.parent != self.specs / "03-technical":
            return "technical"
        if target.is_relative_to(self.specs / "05-non-functional") and target.name != "README.md":
            return "non-functional"
        if target.is_relative_to(self.technical) and target.name != "README.md":
            return "technical"
        return None

    def references(self, ticket_md: Path) -> SpecReferences:
        """Return the specification links of a ``TICKET.md``, and the problems of those links.

        Args:
            ticket_md (Path): The ``TICKET.md``.

        Returns:
            SpecReferences: The links, once each, and the problems.
        """
        found: List[SpecLink] = []
        problems: List[str] = []
        seen: Set[str] = set()
        for text, href in self.LINK.findall(ticket_md.read_text(encoding="utf-8")):
            if self.SCHEME.match(href):
                continue
            text = self._bare(text)
            path_part, _, anchor = href.partition("#")
            target = (ticket_md.parent / path_part).resolve()
            if self.spec_kind(target, text) is None:
                continue
            if not target.is_file():
                problems.append(f"the link {href!r} points to a page that does not exist")
                continue
            if anchor and anchor not in self.anchors.anchors_of(target):
                problems.append(f"the link {href!r} points to an anchor that does not exist")
                continue
            if href not in seen:
                seen.add(href)
                found.append(SpecLink(text=text, href=href))
        if not found and not problems:
            problems.append(
                "no link to a specification page (a use case, screen, business rule, entity, flow, requirement or "
                "decision of docs/specs/) or a design page of docs/technical/. "
                "Link the specification the ticket builds on, or write it first."
            )
        self.logger.debug("Read %d specification links of %s: %d problems.", len(found), ticket_md, len(problems))
        return SpecReferences(links=found, problems=problems)

    def section(self, links: List[SpecLink]) -> str:
        """Return the 📚 Specifications section that lists the links, each with the icon of its kind, between markers.

        Args:
            links (List[SpecLink]): The specification links of the ticket.

        Returns:
            str: The section, without a final new line.
        """
        self.logger.debug("Section: %d links.", len(links))
        heading = self.icons.for_heading(self.HEADING)
        title = f"{heading.icon} {self.HEADING}" if heading else self.HEADING
        lines = [
            self.START,
            f"## {title}",
            "",
            (
                "The specification and design pages of [TICKET.md](TICKET.md), copied by "
                "`python3 .claude/scripts/tickets/ticket_refs.py sync`."
            ),
            "",
        ]
        lines += [self._item(link) for link in links]
        lines.append(self.END)
        return "\n".join(lines)

    def with_section(self, text: str, block: str) -> str:
        """Return a document with the section in place: replacing the one it holds, or after its status line.

        Args:
            text (str): The document.
            block (str): The section.

        Returns:
            str: The document with the section; after its title when it has no status line, at its top without one.
        """
        self.logger.debug("With section.")
        if self.START in text and self.END in text:
            return text[: text.index(self.START)] + block + text[text.index(self.END) + len(self.END) :]
        status = self.STATUS_LINE.search(text)
        if status is None:
            heading = self.TITLE.search(text)
            position = heading.end() if heading else 0
        else:
            position = status.end()
        return text[:position] + "\n\n" + block + "\n\n" + text[position:].lstrip("\n")

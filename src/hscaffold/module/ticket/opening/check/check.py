from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from re import Pattern
from re import compile as compile_pattern
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.module.ticket.opening.check.index import SpecItemIndex


class TicketCheck:
    """The problems of a ``TICKET.md``: what a ticket states must be in the specifications.

    Attributes:
        SECTIONS (ClassVar[Tuple[str, ...]]): The headings every ticket has.
        ROADMAP_FOLDER (ClassVar[str]): The roadmap folder, below the specifications folder.
        LINK (ClassVar[Pattern[str]]): A Markdown link, its target captured.
        specs (Path): The specifications folder.
        index (SpecItemIndex): The index of the specification items.
        logger (Logger): The logger of the check.

    Notes:
        - It returns the problems and raises nothing: the callers decide.
    """

    SECTIONS: ClassVar[Tuple[str, ...]] = (
        "## Roadmap",
        "## What it delivers",
        "## Specifications",
        "## Acceptance criteria",
        "## Out of scope",
    )
    ROADMAP_FOLDER: ClassVar[str] = "00-vision/roadmap"
    LINK: ClassVar[Pattern[str]] = compile_pattern(r"\[[^\]]*\]\(([^)\s]+)\)")

    def __init__(self, specs: Path, index: Optional[SpecItemIndex] = None, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            specs (Path): The specifications folder.
            index (Optional[SpecItemIndex]): The index to use, a new one on ``specs`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.specs = specs
        self.index = index if index else SpecItemIndex(specs)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _sections(self, text: str) -> List[str]:
        """Give one problem for each missing section heading.

        Args:
            text (str): The ticket text.

        Returns:
            List[str]: The problems.
        """
        lines = [line.rstrip() for line in text.splitlines()]
        missing = [f"The section {heading} is missing." for heading in self.SECTIONS if heading not in lines]
        self.logger.debug("%d sections are missing.", len(missing))
        return missing

    def _links(self, text: str, folder: Path) -> Tuple[List[str], bool]:
        """Check the relative links and tell whether one leads to a specification page outside the roadmap.

        Args:
            text (str): The ticket text.
            folder (Path): The ticket's folder, from which the links are resolved.

        Returns:
            Tuple[List[str], bool]: The problems, and whether a specification page outside the roadmap is linked.
        """
        problems: List[str] = []
        linked = False
        specs = self.specs.resolve()
        roadmap = (specs / self.ROADMAP_FOLDER).resolve()
        for target in self.LINK.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path = (folder / target.split("#", 1)[0]).resolve()
            if not path.exists():
                problems.append(f"The link {target} leads to no file.")
            elif path.is_file() and path.is_relative_to(specs) and not path.is_relative_to(roadmap):
                linked = True
        self.logger.debug("Checked the links of a ticket, %d problems.", len(problems))
        return problems, linked

    ############################
    # Publicly Exposed Methods #
    ############################

    def problems(self, text: str, folder: Path, specs: bool = True) -> List[str]:
        """Give the problems of a ticket text.

        Args:
            text (str): The ticket text.
            folder (Path): The ticket's folder, from which the links are resolved.
            specs (bool): Whether to check the IDs and the link to a specification page, or the sections and links only.

        Returns:
            List[str]: One sentence per problem, empty when the text is sound.
        """
        found = self._sections(text)
        link_problems, linked = self._links(text, folder)
        found.extend(link_problems)
        if specs:
            for item in self.index.missing(self.index.cited(text)):
                found.append(f"No specification page holds {item}.")
            if not linked:
                found.append("The ticket links to no specification page outside the roadmap.")
        self.logger.debug("The ticket has %d problems.", len(found))
        return found

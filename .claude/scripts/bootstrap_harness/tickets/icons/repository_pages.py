from __future__ import annotations

# Standard library imports
import os
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Iterable, List, Optional, Set, Tuple


class RepositoryPages:
    """The Markdown pages of a repository that carry icons: the specifications and the ticket documents.

    Attributes:
        SPECS (str): The folder of the specification pages, relative to the root.
        TICKETS (str): The folder of the ticket folders, relative to the root.
        DOCUMENTS (Tuple[str, ...]): The documents of a ticket folder (TKT-1).
        LINK (re.Pattern[str]): A Markdown link with its target.
        root (Path): The root of the repository.
        logger (Logger): Logger instance.
    """

    SPECS: ClassVar[str] = "docs/specs"
    TICKETS: ClassVar[str] = "docs/tickets"
    DOCUMENTS: ClassVar[Tuple[str, ...]] = (
        "TICKET.md",
        "PLAN.md",
        "PROGRESS.md",
        "EXPLAIN.md",
        "IMPLEMENTATION.md",
        "REVIEW.md",
    )
    LINK: ClassVar[re.Pattern[str]] = re.compile(r"\]\(([^)\s]*)")

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the pages of a repository.

        Args:
            root (Path): The root of the repository.
            logger (Optional[Logger]): Logger instance.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def spec_pages(self) -> List[Path]:
        """List every Markdown page below the specifications.

        Returns:
            List[Path]: The pages, sorted.
        """
        pages = sorted((self.root / self.SPECS).rglob("*.md"))
        self.logger.debug("Found %d specification pages.", len(pages))
        return pages

    def ticket_folders(self) -> List[str]:
        """List the IDs of every ticket folder, open ones included.

        Returns:
            List[str]: The folder names, sorted.
        """
        folder = self.root / self.TICKETS
        if not folder.is_dir():
            return []
        return sorted(entry.name for entry in folder.iterdir() if entry.is_dir())

    def ticket_pages(self, done: Iterable[str]) -> List[Path]:
        """List the documents that exist in the folders of the given tickets.

        Args:
            done (Iterable[str]): The IDs of the tickets.

        Returns:
            List[Path]: The documents, sorted.
        """
        pages: List[Path] = []
        for ticket in done:
            for document in self.DOCUMENTS:
                page = self.root / self.TICKETS / ticket / document
                if page.is_file():
                    pages.append(page)
        self.logger.debug("Found %d ticket documents.", len(pages))
        return sorted(pages)

    def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]:
        """Gather, for each page a link targets with an anchor, the anchors asked.

        Args:
            pages (Iterable[Path]): The pages whose links are read.

        Returns:
            Dict[Path, Set[str]]: The anchors asked of each target page.
        """
        asked: Dict[Path, Set[str]] = {}
        for page in pages:
            text = page.read_text(encoding="utf-8")
            for target in self.LINK.findall(text):
                if "#" not in target:
                    continue
                path, anchor = target.split("#", 1)
                if not anchor or "://" in path or path.startswith("mailto:"):
                    continue
                destination = page if not path else Path(os.path.normpath(page.parent / path))
                asked.setdefault(destination, set()).add(anchor)
        return asked

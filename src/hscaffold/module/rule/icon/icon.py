from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Pattern, Tuple

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.document.icon.icon import DocumentIcons


class PageIconCheck:
    """The check that every heading of a Markdown page starts with an icon of the document icon list.

    Attributes:
        HEADING (ClassVar[Pattern[str]]): Matches the start of a heading line, its ``#`` run and its space.
        FENCES (ClassVar[Tuple[str, ...]]): The markers that open and close a fenced block.
        icons (DocumentIcons): The document icon list.
        heading (DocumentHeading): The reader of heading lines.
        text (TextFile): The reader of the pages.
        logger (Logger): The logger of the class.

    Notes:
        - **It never rewrites a page.**
        - It is apart from ``spec check``, which matches headings by their words only (REQ-T07-09).
    """

    HEADING: ClassVar[Pattern[str]] = re.compile(r"^#{1,6} ")
    FENCES: ClassVar[Tuple[str, ...]] = ("```", "~~~")

    def __init__(
        self,
        icons: Optional[DocumentIcons] = None,
        heading: Optional[DocumentHeading] = None,
        text: Optional[TextFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            icons (Optional[DocumentIcons]): The document icon list, the shipped one by default.
            heading (Optional[DocumentHeading]): The reader of heading lines.
            text (Optional[TextFile]): The reader of the pages.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.icons = icons if icons else DocumentIcons()
        self.heading = heading if heading else DocumentHeading()
        self.text = text if text else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def findings(self, text: str, file: str) -> List[RuleFinding]:
        """Report each heading of a page that does not start with an icon of the list.

        Args:
            text (str): The text of the page.
            file (str): The path of the page, as the findings name it.

        Returns:
            List[RuleFinding]: One finding for each such heading, in line order.

        Raises:
            SEDocumentIconListUnreadable: If the icon list cannot be read.
            SEDocumentIconListInvalid: If the icon list is invalid.

        Notes:
            - A heading inside a fenced block is ignored, and a block is closed only by the marker that opened it.
        """
        starts = tuple(f"{icon} " for icon in self.icons.every_icon())
        found: List[RuleFinding] = []
        fence = ""
        for number, line in enumerate(text.split("\n"), start=1):
            stripped = line.lstrip(" ")
            if fence:
                if stripped.startswith(fence):
                    fence = ""
                continue
            fence = next((marker for marker in self.FENCES if stripped.startswith(marker)), "")
            marks = self.HEADING.match(line)
            if marks is None or self.heading.ANCHOR.sub("", line[marks.end() :]).startswith(starts):
                continue
            found.append(
                RuleFinding(kind=FindingKind.ICON_MISSING, subject=self.heading.words(line), file=file, line=number)
            )
        self.logger.info("Found %d headings without an icon in %s.", len(found), file)
        return found

    def inspect(self, root: Path, folder: str) -> List[RuleFinding]:
        """Report the headings without an icon of every Markdown page below a folder.

        Args:
            root (Path): The folder the paths of the findings start from.
            folder (str): The folder to read, as a POSIX path from ``root``.

        Returns:
            List[RuleFinding]: The findings, pages sorted by their path, or none when the folder does not exist.

        Raises:
            SEDocumentIconListUnreadable: If the icon list cannot be read.
            SEDocumentIconListInvalid: If the icon list is invalid.
            SETextFileUnreadable: If a page cannot be read.
        """
        pages = sorted(path.relative_to(root).as_posix() for path in (root / folder).rglob("*.md") if path.is_file())
        found: List[RuleFinding] = []
        for page in pages:
            self.logger.debug("Checking the headings of %s.", page)
            found.extend(self.findings(self.text.read(root / page), page))
        self.logger.info("Found %d headings without an icon in %d pages.", len(found), len(pages))
        return found

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple
from urllib.parse import unquote

# First-party imports
from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.model.module.spec.check.finding.finding import SpecFinding
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.spec.check.structure.structure import StructuralCheck
from hscaffold.module.spec.page.template.template import SpecPageTemplate
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class SpecNavigationCheck(StructuralCheck):
    """Check the breadcrumb, the title, the status line, the footer and the Contents entry of every page.

    Attributes:
        NAME (ClassVar[SpecCheckName]): The name of the check.
        SCHEME (ClassVar[str]): The character that tells a target has a scheme.
        SELECTOR (ClassVar[str]): The character that starts the anchor of a target.
        contents (Dict[Path, Optional[Tuple[int, Set[Path]]]]): For each README, the line of its Contents and the
            files its Contents links, kept.
        heading (DocumentHeading): The comparer of headings by their words.
        logger (Logger): The logger of the check.
    """

    NAME: ClassVar[SpecCheckName] = SpecCheckName.NAVIGATION
    SCHEME: ClassVar[str] = ":"
    SELECTOR: ClassVar[str] = "#"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.heading = DocumentHeading()
        self.contents: Dict[Path, Optional[Tuple[int, Set[Path]]]] = {}

    ############################
    # Internal Helpers Methods #
    ############################

    def _linked(self, readme: SpecDocument) -> Optional[Tuple[int, Set[Path]]]:
        """Read the Contents of a README.

        Args:
            readme (SpecDocument): The README.

        Returns:
            Optional[Tuple[int, Set[Path]]]: The line of the ``## Contents`` heading and the resolved files its
                section links, or ``None`` when the README has no such section.
        """
        if readme.path not in self.contents:
            self.logger.debug("Reading the Contents of %s.", readme.relative)
            self.contents[readme.path] = self._read(readme)
        return self.contents[readme.path]

    def _read(self, readme: SpecDocument) -> Optional[Tuple[int, Set[Path]]]:
        """Find the Contents section of a README and the files it links.

        Args:
            readme (SpecDocument): The README.

        Returns:
            Optional[Tuple[int, Set[Path]]]: The line of the heading and the resolved files linked, or ``None``.
        """
        start = next(
            (line for line, heading, _ in readme.sections() if self.heading.same(heading, readme.CONTENTS)), None
        )
        if start is None:
            self.logger.debug("The README %s has no Contents.", readme.relative)
            return None
        end = len(readme.lines)
        for line, level, _ in readme.headings():
            if line > start and level <= 2:
                end = line - 1
                break
        files: Set[Path] = set()
        for line, target in readme.links():
            written = unquote(target.split(self.SELECTOR)[0])
            if start < line <= end and written and self.SCHEME not in written:
                files.add((readme.path.parent / written).resolve())
        return start, files

    def _page(self, document: SpecDocument) -> List[SpecFinding]:
        """Judge the breadcrumb, the title, the status line and the footer of a page.

        Args:
            document (SpecDocument): The page.

        Returns:
            List[SpecFinding]: The findings.
        """
        found: List[SpecFinding] = []
        if document.breadcrumb() is None:
            found.append(
                self._finding(
                    document,
                    1,
                    "No breadcrumb. Start the page with the links from the home page down to its folder.",
                )
            )
        if document.title() is None:
            found.append(self._finding(document, 1, 'No title. Write one "# " heading.'))
        if not any(line.startswith(SpecPageTemplate.STATUS_PREFIX) for line in document.structural_lines):
            found.append(
                self._finding(document, document.title_line, 'No status line. Write "**Status:**" below the title.')
            )
        if document.footer() is None:
            found.append(
                self._finding(
                    document,
                    max(1, len(document.lines)),
                    "No footer. End the page with a rule and a line that holds the up link.",
                )
            )
        self.logger.debug("The page %s has %d navigation problems.", document.relative, len(found))
        return found

    def _listed(self, document: SpecDocument, tree: SpecTree) -> Optional[SpecFinding]:
        """Judge whether the README of the folder of a page lists it in its Contents.

        Args:
            document (SpecDocument): The page.
            tree (SpecTree): The parsed specifications.

        Returns:
            Optional[SpecFinding]: The finding, on the README or on the page, or ``None`` when it is listed.
        """
        name = tree.id_of(document) or document.path.name
        readme = tree.document(document.path.parent / document.README)
        if readme is None:
            return self._finding(document, 1, f"The folder has no README.md, so {name} is in no Contents.")
        found = self._linked(readme)
        if found is not None and document.path.resolve() in found[1]:
            self.logger.debug("The page %s is in the Contents.", document.relative)
            return None
        return self._finding(readme, found[0] if found else 1, f"{name} is not in the Contents.")

    ############################
    # Publicly Exposed Methods #
    ############################

    def check(self, tree: SpecTree) -> List[SpecFinding]:
        """Check the navigation of every page of a tree.

        Args:
            tree (SpecTree): The parsed specifications.

        Returns:
            List[SpecFinding]: The findings, in the order of the pages.

        Notes:
            - A README is no page: it needs no breadcrumb, no footer and no entry in a Contents.
        """
        self.contents = {}
        findings: List[SpecFinding] = []
        for document in tree.pages():
            findings.extend(self._page(document))
            listed = self._listed(document, tree)
            if listed is not None:
                findings.append(listed)
        self.logger.info("Found %d navigation problems.", len(findings))
        return findings

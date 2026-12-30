from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.model.module.spec.check.finding.finding import SpecFinding
from hscaffold.model.module.spec.kind.enums import SpecOwnerKind
from hscaffold.model.module.spec.kind.kind import SpecKind
from hscaffold.module.spec.check.structure.structure import StructuralCheck
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class SpecIdCheck(StructuralCheck):
    """Check that every page has one ID, in the right place, and that every cited ID resolves.

    Attributes:
        NAME (ClassVar[SpecCheckName]): The name of the check.
        OWNER_PART (ClassVar[str]): The pattern that reads the owner letter and number of an ID.
        TITLE_LEVEL (ClassVar[int]): The level of the heading of an item.
        releases_page (Optional[str]): The releases page from the specifications folder, which needs no ID.
        phases_folder (Optional[str]): The folder of the phase pages from the specifications folder, whose own
            pages need no ID.
        logger (Logger): The logger of the check.

    Notes:
        - BR-F4-01, BR-F4-02, E-F4-02, step 4 of UC-F4-03 and acceptance criterion 1 of UC-F6-10.
        - **The text of a page is never logged**, only the number of findings.
    """

    NAME: ClassVar[SpecCheckName] = SpecCheckName.IDS
    OWNER_PART: ClassVar[str] = r"^[A-Z]+-([A-Z])(\d+)-\d+$"
    TITLE_LEVEL: ClassVar[int] = 1

    def __init__(
        self,
        releases_page: Optional[str] = None,
        phases_folder: Optional[str] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            releases_page (Optional[str]): The releases page from the specifications folder, ``None`` for none.
            phases_folder (Optional[str]): The folder of the phase pages from the specifications folder, ``None``
                for none.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.releases_page = releases_page
        self.phases_folder = phases_folder
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _name(self, document: SpecDocument, spec_id: Optional[str]) -> List[SpecFinding]:
        """Report a page whose file name holds no ID, but the releases page and the phase pages.

        Args:
            document (SpecDocument): The page.
            spec_id (Optional[str]): The ID of the file name.

        Returns:
            List[SpecFinding]: One finding when a page that needs an ID has none, none otherwise.
        """
        if spec_id is not None:
            return []
        parent = document.relative.rpartition("/")[0]
        if document.relative == self.releases_page or parent == self.phases_folder:
            self.logger.debug("A roadmap page needs no ID in its file name.")
            return []
        self.logger.debug("A page has no ID in its file name.")
        message = "No ID in the file name. Start it with the ID of the page."
        return [self._finding(document, document.title_line, message)]

    def _form(
        self, tree: SpecTree, document: SpecDocument, spec_id: str, kind: Optional[SpecKind]
    ) -> List[SpecFinding]:
        """Report an ID that does not have the form of its kind.

        Args:
            tree (SpecTree): The parsed specifications.
            document (SpecDocument): The page.
            spec_id (str): The ID of the file name.
            kind (Optional[SpecKind]): The kind of the page.

        Returns:
            List[SpecFinding]: One finding when the form is wrong, none otherwise.
        """
        if kind is None or re.fullmatch(tree.citation_pattern(), spec_id):
            return []
        self.logger.debug("An ID does not have the form of its kind.")
        message = f"The ID {spec_id} does not have the form of its kind."
        return [self._finding(document, document.title_line, message)]

    def _title(self, document: SpecDocument, spec_id: str) -> List[SpecFinding]:
        """Report a title that does not hold the ID, and the later items of the page.

        Args:
            document (SpecDocument): The page.
            spec_id (str): The ID of the file name.

        Returns:
            List[SpecFinding]: The findings about the title and the second items.
        """
        title = document.title()
        if title is None:
            return []
        found: List[SpecFinding] = []
        if not re.search(SpecTree.BEFORE + re.escape(spec_id) + SpecTree.AFTER, title):
            self.logger.debug("The title of a page does not hold its ID.")
            message = f"The title does not hold {spec_id}, the ID of the file name."
            found.append(self._finding(document, document.title_line, message))
        return found

    def _second_items(self, tree: SpecTree, document: SpecDocument) -> List[SpecFinding]:
        """Report each later heading of level one that holds an ID.

        Args:
            tree (SpecTree): The parsed specifications.
            document (SpecDocument): The page.

        Returns:
            List[SpecFinding]: One finding per second item.
        """
        found: List[SpecFinding] = []
        for line, level, text in document.headings():
            if level != self.TITLE_LEVEL or line <= document.title_line:
                continue
            cited = re.search(tree.citation_pattern(), text)
            if cited:
                message = f"A second item, {cited.group(0)}, is in this page. Give it a page of its own."
                self.logger.debug("A second item at line %d of a page.", line)
                found.append(self._finding(document, line, message))
        return found

    def _expected(self, spec_id: str, kind: SpecKind) -> Tuple[str, Optional[str]]:
        """Work out the folder of a kind of page.

        Args:
            spec_id (str): The ID of the page.
            kind (SpecKind): The kind of the page.

        Returns:
            Tuple[str, Optional[str]]: The section, then the prefix of the owner folder, ``None`` with no owner.
        """
        owner = re.match(self.OWNER_PART, spec_id)
        self.logger.debug("Read the owner of an ID: %s.", owner is not None)
        if kind.owner is SpecOwnerKind.NONE or owner is None:
            return kind.section, None
        return kind.section, f"{owner.group(1).lower()}{int(owner.group(2)):02d}-"

    def _folder(self, document: SpecDocument, spec_id: str, kind: Optional[SpecKind]) -> List[SpecFinding]:
        """Report a page of a known kind that sits in the wrong folder.

        Args:
            document (SpecDocument): The page.
            spec_id (str): The ID of the file name.
            kind (Optional[SpecKind]): The kind of the page.

        Returns:
            List[SpecFinding]: One finding when the folder is wrong, none otherwise.
        """
        if kind is None:
            return []
        section, owner = self._expected(spec_id, kind)
        parts = document.relative.split("/")[:-1]
        head = section.split("/")
        rest = parts[len(head) :] if parts[: len(head)] == head else None
        if rest is not None and owner is not None:
            rest = rest[1:] if rest and rest[0].startswith(owner) else None
        if rest is not None and kind.folder:
            tail = kind.folder.split("/")
            rest = rest if rest[: len(tail)] == tail else None
        if rest is not None:
            self.logger.debug("A page of kind %s is in its folder.", kind.code)
            return []
        target = section if owner is None else f"{section}/{owner}*"
        if owner is not None and kind.folder:
            target = f"{target}/{kind.folder}"
        message = f"{spec_id} is not in the folder of its kind and owner. Move it to {target}."
        return [self._finding(document, document.title_line, message)]

    def _duplicates(self, tree: SpecTree, document: SpecDocument, spec_id: str) -> List[SpecFinding]:
        """Report the other pages that hold the same ID.

        Args:
            tree (SpecTree): The parsed specifications.
            document (SpecDocument): The page.
            spec_id (str): The ID of the file name.

        Returns:
            List[SpecFinding]: One finding when other pages hold the ID, none otherwise.
        """
        others = [each.relative for each in tree.holders(spec_id) if each is not document]
        if not others:
            return []
        self.logger.debug("An ID is held by %d other pages.", len(others))
        message = f"{spec_id} is also the ID of {', '.join(others)}. Give one of them a new ID."
        return [self._finding(document, document.title_line, message)]

    def _citations(self, tree: SpecTree, document: SpecDocument) -> List[SpecFinding]:
        """Report each cited ID that no page holds.

        Args:
            tree (SpecTree): The parsed specifications.
            document (SpecDocument): The document, a README included.

        Returns:
            List[SpecFinding]: One finding per line and ID.
        """
        seen: Set[Tuple[int, str]] = set()
        found: List[SpecFinding] = []
        for line, cited in document.matches(tree.citation_pattern()):
            if (line, cited) in seen or tree.holders(cited):
                continue
            seen.add((line, cited))
            self.logger.debug("A cited ID resolves to no page, at line %d.", line)
            found.append(self._finding(document, line, f"{cited} resolves to no page."))
        return found

    def _page(self, tree: SpecTree, document: SpecDocument) -> List[SpecFinding]:
        """Judge one page for its ID.

        Args:
            tree (SpecTree): The parsed specifications.
            document (SpecDocument): The page.

        Returns:
            List[SpecFinding]: The findings about the ID of the page.
        """
        spec_id = tree.id_of(document)
        found = self._name(document, spec_id)
        self.logger.debug("Judging a page with an ID: %s.", spec_id is not None)
        if spec_id is None:
            return found
        kind = tree.kind_of(document)
        found.extend(self._form(tree, document, spec_id, kind))
        found.extend(self._title(document, spec_id))
        found.extend(self._second_items(tree, document))
        found.extend(self._folder(document, spec_id, kind))
        found.extend(self._duplicates(tree, document, spec_id))
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def check(self, tree: SpecTree) -> List[SpecFinding]:
        """Check the IDs of every page and every citation of every document.

        Args:
            tree (SpecTree): The parsed specifications.

        Returns:
            List[SpecFinding]: The problems found.
        """
        found: List[SpecFinding] = []
        for document in tree.pages():
            found.extend(self._page(tree, document))
        for document in tree.documents:
            found.extend(self._citations(tree, document))
        self.logger.info("Found %d problems in the IDs.", len(found))
        return found

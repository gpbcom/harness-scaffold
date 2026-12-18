from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class SpecCoverageCell:
    """The judge of a Covered by cell, shared by the coverage check and the gate.

    Attributes:
        SELECTOR (ClassVar[str]): The variation selector of the icons, ignored.
        TECHNICAL (ClassVar[str]): The pattern of the technical form.
        NOT_SPECIFIED (ClassVar[str]): The pattern of the not specified form.
        DECISION (ClassVar[str]): The pattern of a decision ID.
        root (Path): The root of the project.
        tree (SpecTree): The pages of the specifications.
        logger (Logger): The logger of the judge.
    """

    SELECTOR: ClassVar[str] = "️"
    TECHNICAL: ClassVar[str] = r"^\U0001f6e0 technical: \[[^\]]*\]\((?P<link>[^)#\s]*)#(?P<anchor>[^)\s]+)\)$"
    NOT_SPECIFIED: ClassVar[str] = r"^\U0001f6ab not specified: (?P<decision>\S+)$"
    DECISION: ClassVar[str] = r"^D\d+$"

    def __init__(self, root: Path, tree: SpecTree, logger: Optional[Logger] = None) -> None:
        """Create the judge.

        Args:
            root (Path): The root of the project.
            tree (SpecTree): The pages of the specifications, already added.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.root = root
        self.tree = tree

    ############################
    # Internal Helpers Methods #
    ############################

    def _page(self, target: Path) -> Optional[SpecDocument]:
        """Find or read the page at a path.

        Args:
            target (Path): The resolved path.

        Returns:
            Optional[SpecDocument]: The page, ``None`` when it is no readable file.
        """
        self.logger.debug("Looking for the page %s.", target.name)
        known = self.tree.document(target)
        if known is not None:
            return known
        try:
            text = target.read_bytes().decode("utf-8")
        except (OSError, UnicodeDecodeError):
            return None
        return SpecDocument(target, target.relative_to(self.root.resolve()).as_posix(), text)

    def _ids_reason(self, text: str) -> Optional[str]:
        """Judge a cell of specification IDs.

        Args:
            text (str): The cell.

        Returns:
            Optional[str]: The reason, ``None`` when every ID has a page.
        """
        tokens = [token.strip() for token in text.split(",")]
        bad = [token for token in tokens if not re.fullmatch(self.tree.citation_pattern(), token)]
        if bad:
            self.logger.warning("The cell holds %d texts that are no ID.", len(bad))
            return (
                f"{', '.join(bad)} is no specification ID, and the cell is no technical or not specified form, "
                "so write IDs separated by commas."
            )
        unknown = [token for token in tokens if not self.tree.holders(token)]
        if unknown:
            self.logger.warning("The cell names %d IDs that have no page.", len(unknown))
            return f"no page has the ID {', '.join(unknown)}."
        return None

    def _technical_reason(self, found: re.Match[str], file: Path) -> Optional[str]:
        """Judge a technical form.

        Args:
            found (re.Match[str]): The match of the technical pattern.
            file (Path): The coverage file the link is relative to.

        Returns:
            Optional[str]: The reason, ``None`` when the page and its anchor exist inside the project.
        """
        link = found.group("link")
        target = (file.parent / link).resolve()
        if not target.is_relative_to(self.root.resolve()):
            self.logger.warning("A technical link leaves the project.")
            return f"the link {link} leaves the project."
        page = self._page(target)
        if page is None:
            self.logger.warning("A technical link names no page.")
            return f"the page {link} does not exist."
        if found.group("anchor") not in page.anchors():
            self.logger.warning("A technical link names no anchor.")
            return f"the page {link} has no anchor {found.group('anchor')}."
        return None

    def _decision_reason(self, decision: str) -> Optional[str]:
        """Judge a not specified form.

        Args:
            decision (str): The text after the colon.

        Returns:
            Optional[str]: The reason, ``None`` when the decision exists.
        """
        if not re.match(self.DECISION, decision):
            self.logger.warning("A not specified form names no decision.")
            return f"{decision} is no decision ID."
        if not self.tree.holders(decision):
            self.logger.warning("A not specified form names an unknown decision.")
            return f"the decision {decision} does not exist."
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def reason(self, text: str, file: Path) -> Optional[str]:
        """Say why a Covered by cell is not valid.

        Args:
            text (str): The cell.
            file (Path): The coverage file the links are relative to.

        Returns:
            Optional[str]: ``None`` when the cell is valid, else the reason in one sentence.
        """
        cell = text.replace(self.SELECTOR, "").strip()
        if not cell:
            self.logger.debug("The cell is empty.")
            return "the Covered by cell is empty."
        technical = re.match(self.TECHNICAL, cell)
        if technical:
            return self._technical_reason(technical, file)
        decision = re.match(self.NOT_SPECIFIED, cell)
        if decision:
            return self._decision_reason(decision.group("decision"))
        return self._ids_reason(cell)

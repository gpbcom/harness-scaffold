from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple
from urllib.parse import unquote

# First-party imports
from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.model.module.spec.check.finding.finding import SpecFinding
from hscaffold.module.spec.check.structure.structure import StructuralCheck
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class SpecLinkCheck(StructuralCheck):
    """Check that every link of every page names a file, a folder and an anchor that exist.

    Attributes:
        NAME (ClassVar[SpecCheckName]): The name of the check.
        SCHEME (ClassVar[str]): The pattern of the start of a target that has a scheme.
        SELECTOR (ClassVar[str]): The character that starts the anchor of a target.
        ROOT (ClassVar[str]): The character that starts an absolute target.
        MARKDOWN (ClassVar[str]): The extension of a file whose anchors are judged.
        VARIATION (ClassVar[str]): The variation selector that an anchor loses.
        exists (Dict[Path, bool]): The answer of the file system for each resolved target, kept.
        outside (Dict[Path, Optional[SpecDocument]]): The Markdown files outside the tree, read once.
        logger (Logger): The logger of the check.
    """

    NAME: ClassVar[SpecCheckName] = SpecCheckName.LINKS
    SCHEME: ClassVar[str] = r"^[A-Za-z][A-Za-z0-9+.\-]*:"
    SELECTOR: ClassVar[str] = "#"
    ROOT: ClassVar[str] = "/"
    MARKDOWN: ClassVar[str] = ".md"
    VARIATION: ClassVar[str] = "️"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.exists: Dict[Path, bool] = {}
        self.outside: Dict[Path, Optional[SpecDocument]] = {}

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_left_alone(self, target: str) -> bool:
        """Tell whether a target is never judged.

        Args:
            target (str): The target as written.

        Returns:
            bool: ``True`` for an empty target, one with a scheme and one that starts with ``/``.
        """
        return not target or target.startswith(self.ROOT) or re.match(self.SCHEME, target) is not None

    def _exists(self, path: Path) -> bool:
        """Ask the file system once about a resolved target.

        Args:
            path (Path): The resolved target.

        Returns:
            bool: ``True`` when a file or a folder is there.
        """
        if path not in self.exists:
            self.exists[path] = path.exists()
            self.logger.debug("Asked the file system about %s: %s.", path, self.exists[path])
        return self.exists[path]

    def _anchors_of(self, path: Path, tree: SpecTree) -> Set[str]:
        """List the anchors of a Markdown file.

        Args:
            path (Path): The resolved file.
            tree (SpecTree): The parsed specifications.

        Returns:
            Set[str]: The anchors of the page, of the file read once when it is outside the tree, or none when it
                cannot be read.
        """
        known = tree.document(path)
        if known is not None:
            return known.anchors()
        if path not in self.outside:
            self.logger.debug("Reading %s, which is outside the tree.", path)
            self.outside[path] = self._read(path, tree)
        found = self.outside[path]
        return found.anchors() if found is not None else set()

    def _read(self, path: Path, tree: SpecTree) -> Optional[SpecDocument]:
        """Read a Markdown file that is outside the tree.

        Args:
            path (Path): The resolved file.
            tree (SpecTree): The parsed specifications.

        Returns:
            Optional[SpecDocument]: The parsed file, or ``None`` when it cannot be read as UTF-8 text.
        """
        try:
            text = path.read_bytes().decode("utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.warning("The file %s cannot be read: %s", path, type(error).__name__)
            return None
        return SpecDocument(path, path.as_posix(), text)

    def _judge(self, document: SpecDocument, line: int, target: str, tree: SpecTree) -> Optional[SpecFinding]:
        """Judge one link.

        Args:
            document (SpecDocument): The page that holds the link.
            line (int): The line of the link.
            target (str): The target as written.
            tree (SpecTree): The parsed specifications.

        Returns:
            Optional[SpecFinding]: The finding, or ``None`` when the link is good or left alone.
        """
        if self._is_left_alone(target):
            self.logger.debug("Left the target %s of %s alone.", target, document.relative)
            return None
        written, selector, fragment = target.partition(self.SELECTOR)
        anchor = unquote(fragment).replace(self.VARIATION, "") if selector else ""
        if not written:
            if selector and anchor not in document.anchors():
                return self._finding(document, line, f"The anchor #{anchor} does not exist.")
            return None
        resolved = (document.path.parent / unquote(written)).resolve()
        held = tree.document(resolved) is not None
        if not held and not self._exists(resolved):
            return self._finding(document, line, f"{written} does not exist.")
        judged = selector and resolved.suffix == self.MARKDOWN and (held or resolved.is_file())
        if judged and anchor not in self._anchors_of(resolved, tree):
            return self._finding(document, line, f"The anchor #{anchor} of {written} does not exist.")
        self.logger.debug("The link %s of %s is good.", target, document.relative)
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def check(self, tree: SpecTree) -> List[SpecFinding]:
        """Check the links of every document of a tree.

        Args:
            tree (SpecTree): The parsed specifications.

        Returns:
            List[SpecFinding]: The broken links, in the order of the documents and of their lines.

        Notes:
            - Nothing is ever fetched: a target with a scheme is left alone.
        """
        self.exists = {}
        self.outside = {}
        findings: List[SpecFinding] = []
        for document in tree.documents:
            links: List[Tuple[int, str]] = document.links()
            for line, target in links:
                found = self._judge(document, line, target, tree)
                if found is not None:
                    findings.append(found)
        self.logger.info("Found %d broken links.", len(findings))
        return findings

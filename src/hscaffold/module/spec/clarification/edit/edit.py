from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnwritable
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.spec.clarification.edit.edit import ClarificationEdit
from hscaffold.module.spec.clarification.exception import SEClarificationEditRefused


class SpecPageEdit:
    """The write of the approved edits to specification pages.

    Attributes:
        ENCODING (ClassVar[str]): The encoding of a page.
        LINE_FEED (ClassVar[str]): The character that ends a line.
        CARRIAGE_RETURN (ClassVar[str]): The character that may precede a line feed.
        REMOVED_MARK (ClassVar[str]): The start of a removed line in ``lines``.
        ADDED_MARK (ClassVar[str]): The start of an added line in ``lines``.
        folder (Path): The specifications folder.
        logger (Logger): The logger of the edit.

    Notes:
        - A line is compared as ``SpecDocument`` reads it: split on a line feed, one trailing carriage return removed,
          a byte order mark kept.
        - **The text of a page is never logged or quoted**, only its path and its line number.
        - **Several edits are written all or none**: every one is checked before any page is written, and a page
          already written is put back when a later write fails.
    """

    ENCODING: ClassVar[str] = "utf-8"
    LINE_FEED: ClassVar[str] = "\n"
    CARRIAGE_RETURN: ClassVar[str] = "\r"
    REMOVED_MARK: ClassVar[str] = "- "
    ADDED_MARK: ClassVar[str] = "+ "

    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None:
        """Create the editor of the pages of a specifications folder.

        Args:
            folder (Path): The specifications folder.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.folder = folder
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refused(self, edit: ClarificationEdit, reason: str, with_line: bool) -> SEClarificationEditRefused:
        """Build the exception of an edit that cannot be applied.

        Args:
            edit (ClarificationEdit): The refused edit.
            reason (str): What is wrong, without any text of the page.
            with_line (bool): Whether the cause names the line.

        Returns:
            SEClarificationEditRefused: The exception to raise.
        """
        place = f"{edit.page}, line {edit.line}" if with_line else edit.page
        self.logger.debug("Building the refusal of the edit of %s.", place)
        return SEClarificationEditRefused(
            f"Cannot apply the edit of {place}: {reason}.",
            "Ask the clarification questions again, so that the edit is made from the page as it is now.",
        )

    def _located(self, edit: ClarificationEdit) -> Path:
        """Find the page of an edit, which must be inside the folder.

        Args:
            edit (ClarificationEdit): The edit.

        Returns:
            Path: The resolved path of the page.

        Raises:
            SEClarificationEditRefused: If the page is outside the folder.
        """
        root = self.folder.resolve()
        path = (root / edit.page).resolve()
        if root != path and root not in path.parents:
            self.logger.error("Refused the edit of %s: it is outside the folder.", edit.page)
            raise self._refused(edit, "the page is outside the specifications folder", False)
        self.logger.debug("Located the page %s.", edit.page)
        return path

    def _parts(self, edit: ClarificationEdit, path: Path) -> List[str]:
        """Read the page of an edit and split it on its line feeds.

        Args:
            edit (ClarificationEdit): The edit.
            path (Path): The page.

        Returns:
            List[str]: The lines, each keeping its carriage return.

        Raises:
            SEClarificationEditRefused: If the page is missing, unreadable or not UTF-8.
        """
        try:
            text = path.read_bytes().decode(self.ENCODING)
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Refused the edit of %s: %s.", edit.page, type(error).__name__)
            raise self._refused(edit, f"the page cannot be read as UTF-8 ({type(error).__name__})", False) from error
        self.logger.debug("Read the page %s.", edit.page)
        return text.split(self.LINE_FEED)

    def _change(self, edit: ClarificationEdit, parts: List[str]) -> None:
        """Put the new text of an edit in place of its line, the other lines keeping their positions.

        Args:
            edit (ClarificationEdit): The edit.
            parts (List[str]): The lines of the page, changed in place.

        Raises:
            SEClarificationEditRefused: If the page has no such line or holds another text on it.
        """
        index = edit.line - 1
        if index >= len(parts) or (index == len(parts) - 1 and not parts[index] and len(parts) > 1):
            self.logger.error("Refused the edit of %s: no line %d.", edit.page, edit.line)
            raise self._refused(edit, "the page has no such line", True)
        current = parts[index]
        ending = self.CARRIAGE_RETURN if current.endswith(self.CARRIAGE_RETURN) else ""
        if current.removesuffix(self.CARRIAGE_RETURN) != edit.before:
            self.logger.error("Refused the edit of %s: line %d changed.", edit.page, edit.line)
            raise self._refused(edit, "the line is no longer the one shown", True)
        parts[index] = (ending + self.LINE_FEED).join(edit.after.split(self.LINE_FEED)) + ending
        self.logger.debug("Changed line %d of %s.", edit.line, edit.page)

    def _unwritten(self, edits: Sequence[ClarificationEdit]) -> SEClarificationEditRefused:
        """Build the exception of edits whose pages cannot all be written.

        Args:
            edits (Sequence[ClarificationEdit]): The edits.

        Returns:
            SEClarificationEditRefused: The exception to raise.
        """
        pages = list(dict.fromkeys(edit.page for edit in edits))
        reason = "the page cannot be written" if len(pages) == 1 else "a page cannot be written"
        self.logger.debug("Building the refusal of the edits of %d pages.", len(pages))
        return SEClarificationEditRefused(
            f"Cannot apply the edit of {', '.join(pages)}: {reason}.",
            "Ask the clarification questions again, so that the edit is made from the page as it is now.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def lines(self, edit: ClarificationEdit) -> List[str]:
        """List the lines that show an edit: the removed line, then each added line.

        Args:
            edit (ClarificationEdit): The edit to show.

        Returns:
            List[str]: ``"- "`` and the line before, then ``"+ "`` and each line after.
        """
        shown = [self.REMOVED_MARK + edit.before]
        shown.extend(self.ADDED_MARK + line for line in edit.after.split(self.LINE_FEED))
        self.logger.debug("Showing an edit of %d lines.", len(shown))
        return shown

    def apply(self, edit: ClarificationEdit) -> None:
        """Replace one line of one page, when the page still holds the line the person was shown.

        Args:
            edit (ClarificationEdit): The approved edit.

        Raises:
            SEClarificationEditRefused: If the page is outside the folder, missing, not UTF-8, has no such line, holds
                another text on it or cannot be written, and then the page is as it was.
        """
        path = self._located(edit)
        parts = self._parts(edit, path)
        self._change(edit, parts)
        try:
            TextFile().replace(path, self.LINE_FEED.join(parts).encode(self.ENCODING))
        except SETextFileUnwritable as error:
            self.logger.error("Refused the edit of %s: %s.", edit.page, type(error).__name__)
            raise self._refused(edit, "the page cannot be written", False) from error
        self.logger.info("Applied the edit of %s, line %d.", edit.page, edit.line)

    def apply_all(self, edits: Sequence[ClarificationEdit]) -> None:
        """Write several approved edits as one, when every page still holds the lines the person was shown.

        Args:
            edits (Sequence[ClarificationEdit]): The approved edits, none writing nothing.

        Raises:
            SEClarificationEditRefused: If any edit cannot be applied, as for ``apply``, if two edits name the same
                line of a page, or if a page cannot be written, and then every page is as it was.
        """
        pages: Dict[Path, List[str]] = {}
        named: Set[Tuple[Path, int]] = set()
        for edit in edits:
            path = self._located(edit)
            if (path, edit.line) in named:
                self.logger.error("Refused the edit of %s: line %d is named twice.", edit.page, edit.line)
                raise self._refused(edit, "two edits name the same line", True)
            named.add((path, edit.line))
            if path not in pages:
                pages[path] = self._parts(edit, path)
            self._change(edit, pages[path])
        try:
            TextFile().replace_all({path: self.LINE_FEED.join(parts) for path, parts in pages.items()})
        except SETextFileUnwritable as error:
            self.logger.error("Refused %d edits: %s.", len(edits), type(error).__name__)
            raise self._unwritten(edits) from error
        self.logger.info("Applied %d edits to %d pages.", len(edits), len(pages))

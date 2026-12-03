from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional


class DocumentLinks:
    """The check of the links of a ticket's documents: each file and line they name opens where it says (TKT-14).

    Attributes:
        LINE_FRAGMENT_PATTERN (re.Pattern[str]): A line fragment, ``L42`` or ``L42-L50``.
        TEXT_LINE_PATTERN (re.Pattern[str]): The line a link text names, as ``path:42``.
        SCHEME_PATTERN (re.Pattern[str]): A link to another site, such as ``https:``.
        COMMENT_PATTERN (re.Pattern[str]): An HTML comment.
        FENCE_PATTERN (re.Pattern[str]): A fenced code block.
        logger (Logger): Logger instance.

    Notes:
        - A link resolves when its file exists, its line ``#L<n>`` or range ``#L<a>-L<b>`` is inside it, and a
          ``path:42`` link text matches its ``#L42``.
        - Paths in HTML comments and fenced code blocks are commands, not references: they are left out.
    """

    LINE_FRAGMENT_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"^L(\d+)(?:-L?(\d+))?$")
    TEXT_LINE_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r":(\d+)(?:-(\d+))?`?$")
    SCHEME_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"^[a-z][a-z0-9+.-]*:", re.IGNORECASE)
    COMMENT_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"<!--.*?-->", re.DOTALL)
    FENCE_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"^```.*?^```", re.DOTALL | re.MULTILINE)

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the check of the links.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _line_count(self, path: Path) -> int:
        """Return the number of lines of a text file.

        Args:
            path (Path): The file.

        Returns:
            int: Its number of lines.
        """
        return len(path.read_text(encoding="utf-8", errors="replace").splitlines())

    ############################
    # Publicly Exposed Methods #
    ############################

    def strip_non_prose(self, text: str) -> str:
        """Return a document without its HTML comments and fenced code blocks, where paths are commands.

        Args:
            text (str): The document.

        Returns:
            str: Its prose.
        """
        self.logger.debug("Strip non prose.")
        text = self.COMMENT_PATTERN.sub(" ", text)
        return self.FENCE_PATTERN.sub(" ", text)

    def link_problems(self, folder: Path, name: str, text: str, target: str) -> List[str]:
        """Return what is wrong with one link of a ticket document.

        Args:
            folder (Path): The ticket's folder, which the link is relative to.
            name (str): The document.
            text (str): The text of the link.
            target (str): Its target.

        Returns:
            List[str]: The problem, a missing file, a line outside it or a wrong line, or nothing.
        """
        if self.SCHEME_PATTERN.match(target) or target.startswith("#"):
            return []
        file_part, _, fragment = target.partition("#")
        resolved = (folder / file_part).resolve()
        if not resolved.exists():
            self.logger.debug("The link %s of %s points at no file.", target, name)
            return [f"{name}: the link ({target}) points at a file that does not exist."]
        if not fragment or resolved.suffix == ".md" or resolved.is_dir():
            return []
        found = self.LINE_FRAGMENT_PATTERN.match(fragment)
        if found is None:
            return [f"{name}: the link ({target}) must point at a line, as #L42 or #L42-L50."]
        first = int(found.group(1))
        last = int(found.group(2) or first)
        count = max(self._line_count(resolved), 1)
        if not 1 <= first <= last <= count:
            return [f"{name}: the link ({target}) points outside {file_part.split('/')[-1]}, which has {count} lines."]
        named = self.TEXT_LINE_PATTERN.search(text.strip())
        if named and int(named.group(1)) != first:
            return [f"{name}: the link text {text} names line {named.group(1)} but the link opens line {first}."]
        return []

    def is_known_file(self, top: Path, folder: Path, candidate: str) -> bool:
        """Tell whether a text names a file of the repository or of the ticket's folder.

        Args:
            top (Path): The ticket's home.
            folder (Path): The ticket's folder.
            candidate (str): The text.

        Returns:
            bool: ``True`` when such a file exists.
        """
        return bool(candidate) and ((top / candidate).is_file() or (folder / candidate).is_file())

from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.layout.paths.retired_lines import RetiredLines


class TicketDocumentsRewriter:
    """The rewrite of the documents of the done tickets, so that they name the moved paths (D576, D579).

    Attributes:
        TICKETS (str): The folder of the tickets' documents, relative to the root.
        SUFFIXES (Tuple[str, ...]): The suffixes of the documents rewritten.
        NAME_CONTINUATION (str): The characters that, with letters and digits, make a key part of a longer name.
        root (Path): The repository's root.
        moves (Dict[str, str]): Each old file path or dotted module, with its new one.
        retired (RetiredLines): The rewriter of the retired service paths.
        pattern (Optional[re.Pattern[str]]): The keys of ``moves``, longest first, or ``None`` without a move.
        logger (Logger): Logger instance.

    Notes:
        - **A key followed by a letter, a digit, ``_`` or ``-`` is left as it is, and so is a shorter key that
          would start at the same place**: the name is a longer one.
        - **A key followed by ``.`` and a letter or a digit is left too**: it names a member of a longer dotted name,
          and rewriting a name that a longer key already rewrote would break idempotency.
        - Rewriting is idempotent, so the script can run again on the same documents.
    """

    TICKETS: ClassVar[str] = "docs/tickets"
    SUFFIXES: ClassVar[Tuple[str, ...]] = (".md", ".json", ".yaml")
    NAME_CONTINUATION: ClassVar[str] = "_-"

    def __init__(self, root: Path, moves: Dict[str, str], logger: Optional[Logger] = None) -> None:
        """Create the rewriter.

        Args:
            root (Path): The repository's root.
            moves (Dict[str, str]): Each old file path or dotted module, with its new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.root = root
        self.moves = moves
        self.logger = logger if logger else getLogger(__name__)
        self.retired = RetiredLines(self.logger)
        keys = sorted(moves, key=len, reverse=True)
        self.pattern = re.compile("|".join(re.escape(key) for key in keys)) if keys else None

    ############################
    # Internal Helpers Methods #
    ############################

    def _replace_move(self, found: re.Match[str]) -> str:
        """Give the new name of one key found, unless a longer name continues it.

        Args:
            found (re.Match[str]): The key found.

        Returns:
            str: Its replacement, or the text found when it is the start of a longer name.
        """
        following = found.string[found.end() : found.end() + 2]
        if following and (following[0].isalnum() or following[0] in self.NAME_CONTINUATION):
            self.logger.debug("%s starts a longer name and is kept.", found.group(0))
            return found.group(0)
        if following[:1] == "." and following[1:].isalnum():
            self.logger.debug("%s starts a longer name and is kept.", found.group(0))
            return found.group(0)
        self.logger.debug("Replaced %s with its new name.", found.group(0))
        return self.moves[found.group(0)]

    def _documents(self, ticket: str) -> List[Path]:
        """List the documents of a ticket.

        Args:
            ticket (str): The ticket's ID.

        Returns:
            List[Path]: The files with a suffix of ``SUFFIXES``, sorted, or none for a missing folder.
        """
        folder = self.root / self.TICKETS / ticket
        if not folder.is_dir():
            self.logger.debug("The ticket %s has no documents.", ticket)
            return []
        return [path for path in sorted(folder.rglob("*")) if path.is_file() and path.suffix in self.SUFFIXES]

    ############################
    # Publicly Exposed Methods #
    ############################

    def rewrite_text(self, text: str) -> str:
        """Rewrite the retired paths and the moved names of a text.

        Args:
            text (str): The text.

        Returns:
            str: The text with each retired service path and each key of the moves replaced.
        """
        rewritten = "".join(self.retired.rewrite_line(line) for line in text.splitlines(keepends=True))
        if self.pattern is not None:
            rewritten = self.pattern.sub(self._replace_move, rewritten)
        self.logger.debug("Rewrote a text of %d characters.", len(text))
        return rewritten

    def would_change(self, ticket: str) -> List[str]:
        """List the documents of a ticket that a rewrite would change, writing nothing.

        Args:
            ticket (str): The ticket's ID, such as ``T1.20``.

        Returns:
            List[str]: The POSIX paths, relative to the root and sorted, of the files that would change.
        """
        found: List[str] = []
        for path in self._documents(ticket):
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                self.logger.warning("The file %s cannot be read as UTF-8 and is left out.", path)
                continue
            if self.rewrite_text(text) != text:
                found.append(path.relative_to(self.root).as_posix())
        self.logger.debug("%d documents of %s would change.", len(found), ticket)
        return sorted(found)

    def rewrite_ticket(self, ticket: str) -> List[str]:
        """Rewrite, in place, the documents of one ticket.

        Args:
            ticket (str): The ticket's ID, such as ``T1.20``.

        Returns:
            List[str]: The POSIX paths, relative to the root and sorted, of the files changed.
        """
        changed = self.would_change(ticket)
        for relative in changed:
            path = self.root / relative
            path.write_text(self.rewrite_text(path.read_text(encoding="utf-8")), encoding="utf-8")
        self.logger.info("Rewrote %d documents of %s.", len(changed), ticket)
        return changed

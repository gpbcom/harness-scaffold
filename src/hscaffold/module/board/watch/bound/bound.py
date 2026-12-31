from __future__ import annotations

# Standard library imports
import re
from fnmatch import fnmatchcase
from logging import Logger, getLogger
from typing import Optional, Sequence

# First-party imports
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.module.board.watch.catalog.catalog import BoardWatchCatalog
from hscaffold.model.module.board.watch.catalog.enums import WatchReason


class CommentBounds:
    """Judge the deterministic bounds of BR-F6-08 on one review comment.

    Attributes:
        catalog(BoardWatchCatalog): The catalogue, which holds what is protected and the reserved words.
        logger (Logger): The logger of the bounds.

    Notes:
        - A protected pattern is matched whatever the case, against the path and each of its ends, so that a nested
          dependency or settings file is protected too.
        - **The body of a comment is never logged.**
    """

    def __init__(self, catalog: BoardWatchCatalog, logger: Optional[Logger] = None) -> None:
        """Create the bounds.

        Args:
            catalog(BoardWatchCatalog): The catalogue of the watch.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        self.catalog = catalog
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _names(self, body: str, path: str) -> bool:
        """Tell whether a text names a full path, and not a longer path that holds it.

        Args:
            body (str): The text.
            path (str): The path.

        Returns:
            bool: ``True`` when the path stands on its own in the text, a final full stop aside.
        """
        return re.search(rf"(?<![\w./-]){re.escape(path)}(?![\w/-]|\.\w)", body) is not None

    def _protected(self, target: str, body: str) -> bool:
        """Tell whether a comment touches a protected file (bound 3).

        Args:
            target (str): The file the comment is on.
            body (str): The body of the comment, in lower case.

        Returns:
            bool: ``True`` when the file matches a protected pattern or the body holds a protected name.
        """
        parts = target.lower().split("/")
        ends = ["/".join(parts[start:]) for start in range(len(parts))]
        by_path = any(fnmatchcase(end, pattern.lower()) for pattern in self.catalog.protected_paths for end in ends)
        protected = by_path or any(name.lower() in body for name in self.catalog.protected_names)
        self.logger.debug("The comment %s a protected file.", "touches" if protected else "does not touch")
        return protected

    def _reserved(self, body: str) -> bool:
        """Tell whether a comment asks for an action reserved to a person (bound 4).

        Args:
            body (str): The body of the comment, in lower case.

        Returns:
            bool: ``True`` when the body holds a reserved word as a whole word.
        """
        reserved = any(
            re.search(rf"(?<!\w){re.escape(word.lower())}(?!\w)", body) for word in self.catalog.reserved_words
        )
        self.logger.debug("The comment %s a reserved action.", "names" if reserved else "does not name")
        return reserved

    ############################
    # Publicly Exposed Methods #
    ############################

    def target(self, comment: ReviewComment, files: Sequence[str]) -> Optional[str]:
        """Find the one file of the diff a comment is on (bound 1).

        Args:
            comment (ReviewComment): The comment.
            files (Sequence[str]): The files of the diff.

        Returns:
            Optional[str]: The path of an inline comment when the diff holds it, or for a comment with no path the one
            file its body names, else ``None``.
        """
        if comment.path is not None:
            found = comment.path if comment.path in files else None
        else:
            named = sorted({path for path in files if self._names(comment.body, path)})
            found = named[0] if len(named) == 1 else None
        self.logger.debug("Comment %s %s one file of the diff.", comment.id, "is on" if found else "is not on")
        return found

    def failed(self, comment: ReviewComment, files: Optional[Sequence[str]]) -> Optional[WatchReason]:
        """Give the first deterministic bound a comment fails.

        Args:
            comment (ReviewComment): The comment.
            files (Optional[Sequence[str]]): The files of the diff, ``None`` when it cannot be read.

        Returns:
            Optional[WatchReason]: The reason of the first failed bound, ``None`` when every bound holds.
        """
        body = comment.body.lower()
        target = self.target(comment, files) if files is not None else None
        reason: Optional[WatchReason] = None
        if files is None:
            reason = WatchReason.DIFF_UNREADABLE
        elif target is None:
            reason = WatchReason.NOT_ON_THE_DIFF
        elif self._protected(target, body):
            reason = WatchReason.PROTECTED_FILE
        elif self._reserved(body):
            reason = WatchReason.RESERVED_ACTION
        self.logger.debug("Comment %s fails: %s.", comment.id, reason.value if reason else "no bound")
        return reason

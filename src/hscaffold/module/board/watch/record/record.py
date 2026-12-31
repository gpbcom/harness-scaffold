from __future__ import annotations

# Standard library imports
from hashlib import sha256
from logging import Logger, getLogger
from typing import Dict, List, Optional, Sequence

# First-party imports
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.module.board.watch.catalog.catalog import BoardWatchCatalog
from hscaffold.model.module.board.watch.catalog.enums import WatchReason
from hscaffold.model.module.board.watch.comment.comment import WatchedComment
from hscaffold.model.module.board.watch.enums import CommentOutcome, CommentVerdict
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.board.watch.sort.sort import CommentSorter


class CommentRecorder:
    """Merge the comments the host gives into those a watch holds (UC-F6-08, step 4).

    Attributes:
        sorter (CommentSorter): Sorts the comments by their author.
        catalog(BoardWatchCatalog): The sentences of the reasons.
        logger (Logger): The logger of the recorder.

    Notes:
        - A comment with a verdict and the same body keeps its record; an edited one starts again.
        - The marker of the engine counts only from an account that is allowed, so that a stranger cannot hide a
          comment with it.
        - **The body of a comment is never logged.**
    """

    def __init__(self, sorter: CommentSorter, catalog: BoardWatchCatalog, logger: Optional[Logger] = None) -> None:
        """Create the recorder.

        Args:
            sorter (CommentSorter): The sorter of the authors.
            catalog(BoardWatchCatalog): The catalogue of the watch.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        self.sorter = sorter
        self.catalog = catalog
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _new(self, comment: ReviewComment, body_sha: str) -> WatchedComment:
        """Write the first record of a comment.

        Args:
            comment (ReviewComment): The comment of the host.
            body_sha (str): The SHA-256 of its body.

        Returns:
            WatchedComment: Answered for an own answer, reported for an author who is not allowed, else pending.
        """
        allowed = self.sorter.allowed(comment.author)
        verdict: Optional[CommentVerdict] = None
        outcome = CommentOutcome.PENDING
        reason = WatchReason.PENDING
        if allowed and self.sorter.own(comment):
            verdict, outcome, reason = CommentVerdict.OWN, CommentOutcome.ANSWERED, WatchReason.OWN_ANSWER
        elif not allowed:
            verdict, outcome, reason = CommentVerdict.NOT_ALLOWED, CommentOutcome.REPORTED, WatchReason.NOT_ALLOWED
        self.logger.debug("The comment %s is recorded as %s.", comment.id, outcome.value)
        return WatchedComment.model_validate(
            {
                "id": comment.id,
                "author": comment.author,
                "allowed": allowed,
                "path": comment.path,
                "line": comment.line if comment.path is not None else None,
                "body-sha": body_sha,
                "verdict": verdict,
                "reason": self.catalog.reason(reason),
                "outcome": outcome,
            }
        )

    def _revoked(self, record: WatchedComment) -> WatchedComment:
        """Report a pending comment whose author is no longer allowed.

        Args:
            record (WatchedComment): The record.

        Returns:
            WatchedComment: The record as it is, or reported as not allowed.
        """
        if record.outcome is not CommentOutcome.PENDING or self.sorter.allowed(record.author):
            self.logger.debug("The record of the comment %s is kept.", record.id)
            return record
        self.logger.info("The author of the comment %s is no longer allowed.", record.id)
        return record.model_copy(
            update={
                "allowed": False,
                "verdict": CommentVerdict.NOT_ALLOWED,
                "outcome": CommentOutcome.REPORTED,
                "reason": self.catalog.reason(WatchReason.NOT_ALLOWED),
            }
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def waiting(self, comment: WatchedComment) -> bool:
        """Tell whether a comment still has to be judged.

        Args:
            comment (WatchedComment): The record.

        Returns:
            bool: ``True`` when it is pending with no verdict.
        """
        return comment.outcome is CommentOutcome.PENDING and comment.verdict is None

    def record(self, watch: PullRequestWatch, found: Sequence[ReviewComment], full: bool) -> List[WatchedComment]:
        """Give the comments of a watch once the host was read.

        Args:
            watch (PullRequestWatch): The watch, with the comments and the round of the last one.
            found (Sequence[ReviewComment]): The comments the host gives.
            full (bool): Whether the host was asked for every comment.

        Returns:
            List[WatchedComment]: The records. After a full read, a comment that still had to be judged and is gone
            is dropped, unless the round names it.
        """
        records: Dict[str, WatchedComment] = {comment.id: comment for comment in watch.comments}
        for comment in found:
            body_sha = sha256(comment.body.encode("utf-8", errors="surrogatepass")).hexdigest()
            old = records.get(comment.id)
            if old is None or old.body_sha != body_sha or old.verdict is None:
                records[comment.id] = self._new(comment, body_sha)
        if full:
            kept = {comment.id for comment in found} | set(watch.round.comments if watch.round else [])
            records = {key: value for key, value in records.items() if key in kept or not self.waiting(value)}
        self.logger.debug("The pull request %d has %d recorded comments.", watch.number, len(records))
        return [self._revoked(value) for value in records.values()]

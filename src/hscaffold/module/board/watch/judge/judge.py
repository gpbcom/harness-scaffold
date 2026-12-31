from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.module.board.watch.catalog.catalog import BoardWatchCatalog
from hscaffold.model.module.board.watch.catalog.enums import WatchReason
from hscaffold.model.module.board.watch.classification.enums import ClassifierVerdict
from hscaffold.model.module.board.watch.comment.comment import WatchedComment
from hscaffold.model.module.board.watch.enums import CommentOutcome, CommentVerdict
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.board.watch.bound.bound import CommentBounds
from hscaffold.module.board.watch.classifier.classifier import CommentClassifier
from hscaffold.module.board.watch.diff.diff import PullRequestFiles
from hscaffold.module.board.watch.exception import SEWatchClassifierFailed, SEWatchClassifierHeld


class CommentJudge:
    """Judge the comments of a pull request that qualifies for a fix round (UC-F6-08, steps 6 and 7).

    Attributes:
        classifier (CommentClassifier): Asks an agent whether one comment is simple.
        bounds (CommentBounds): The deterministic bounds of BR-F6-08.
        files (PullRequestFiles): Reads the files of the diff.
        catalog(BoardWatchCatalog): The sentences of the reasons.
        max_comments (int): The most comments judged at once on one pull request.
        logger (Logger): The logger of the judge.

    Notes:
        - **The body of a comment is never logged.**
    """

    def __init__(
        self,
        classifier: CommentClassifier,
        files: PullRequestFiles,
        catalog: BoardWatchCatalog,
        max_comments: int,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the judge.

        Args:
            classifier (CommentClassifier): The classifier.
            files (PullRequestFiles): The reader of the diff.
            catalog(BoardWatchCatalog): The catalogue of the watch.
            max_comments (int): The ``max-comments`` setting.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        self.classifier = classifier
        self.bounds = CommentBounds(catalog)
        self.files = files
        self.catalog = catalog
        self.max_comments = max_comments
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _verdict(
        self, record: WatchedComment, verdict: Optional[CommentVerdict], reason: WatchReason
    ) -> WatchedComment:
        """Write a verdict on a record: a comment that is not simple is reported, any other stays pending.

        Args:
            record (WatchedComment): The record.
            verdict (Optional[CommentVerdict]): The verdict, ``None`` when it is not judged.
            reason (WatchReason): Why.

        Returns:
            WatchedComment: The new record.
        """
        outcome = CommentOutcome.REPORTED if verdict is CommentVerdict.NOT_SIMPLE else CommentOutcome.PENDING
        self.logger.debug("The comment %s is %s: %s.", record.id, outcome.value, reason.value)
        return record.model_copy(update={"verdict": verdict, "outcome": outcome, "reason": self.catalog.reason(reason)})

    async def _classified(
        self, watch: PullRequestWatch, record: WatchedComment, comment: ReviewComment, files: Optional[List[str]]
    ) -> WatchedComment:
        """Classify one comment, then apply the bounds to a simple one.

        Args:
            watch (PullRequestWatch): The watched pull request.
            record (WatchedComment): The record of the comment.
            comment (ReviewComment): The comment of the host.
            files (Optional[List[str]]): The files of the diff, ``None`` when it cannot be read.

        Returns:
            WatchedComment: The judged record.
        """
        try:
            answer = await self.classifier.classify(watch, comment, files or [])
        except SEWatchClassifierHeld:
            self.logger.warning("The comment %s waits for the next round.", record.id)
            return self._verdict(record, None, WatchReason.PENDING)
        except SEWatchClassifierFailed:
            self.logger.warning("The comment %s has no answer and is reported.", record.id)
            return self._verdict(record, CommentVerdict.NOT_SIMPLE, WatchReason.CLASSIFIER_FAILED)
        verdict = CommentVerdict.NOT_SIMPLE
        reason = WatchReason(answer.reason.value)
        if answer.verdict is ClassifierVerdict.SIMPLE:
            failed = self.bounds.failed(comment, files)
            if failed is None:
                verdict = CommentVerdict.SIMPLE
            else:
                reason = failed
        self.logger.info("Judged the comment %s as %s.", record.id, verdict.value)
        return self._verdict(record, verdict, reason)

    ############################
    # Publicly Exposed Methods #
    ############################

    def held(self, records: Sequence[WatchedComment], reason: WatchReason) -> List[WatchedComment]:
        """Leave unjudged the comments of a pull request that does not qualify.

        Args:
            records (Sequence[WatchedComment]): The records of the watch.
            reason (WatchReason): Why the pull request does not qualify.

        Returns:
            List[WatchedComment]: The records, those with no verdict naming the reason.
        """
        judged = [self._verdict(record, None, reason) if record.verdict is None else record for record in records]
        self.logger.debug("Held %d comments: %s.", len(judged), reason.value)
        return judged

    async def judge(self, watch: PullRequestWatch, found: Sequence[ReviewComment]) -> List[WatchedComment]:
        """Judge the pending comments of a pull request that qualifies.

        Args:
            watch (PullRequestWatch): The watched pull request.
            found (Sequence[ReviewComment]): The comments the host gives.

        Returns:
            List[WatchedComment]: The records. Above ``max_comments`` pending comments, each is reported and none is
            classified.
        """
        pending = {
            record.id for record in watch.comments if record.allowed and record.outcome is CommentOutcome.PENDING
        }
        if len(pending) > self.max_comments:
            self.logger.info("The pull request %d has too many comments: %d.", watch.number, len(pending))
            return [
                self._verdict(record, CommentVerdict.NOT_SIMPLE, WatchReason.TOO_MANY_COMMENTS)
                if record.id in pending
                else record
                for record in watch.comments
            ]
        bodies = {comment.id: comment for comment in found}
        waiting = {record.id for record in watch.comments if record.id in pending and record.verdict is None} & set(
            bodies
        )
        files = await self.files.changed(watch.base, watch.head_sha) if waiting else None
        records: List[WatchedComment] = []
        for record in watch.comments:
            if record.id in waiting:
                record = await self._classified(watch, record, bodies[record.id], files)
            records.append(record)
        self.logger.info("Judged %d comments of the pull request %d.", len(waiting), watch.number)
        return records

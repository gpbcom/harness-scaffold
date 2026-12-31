from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import SEGitHostError
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.module.board.watch.catalog.catalog import BoardWatchCatalog
from hscaffold.model.module.board.watch.comment.comment import WatchedComment
from hscaffold.model.module.board.watch.enums import CommentOutcome
from hscaffold.model.module.board.watch.watch import PullRequestWatch


class RoundAnswers:
    """The answers to the comments whose fix a round pushed (UC-F6-09).

    Attributes:
        ANSWER (ClassVar[str]): The text of an answer.
        host (GitHostAdapter): The Git host adapter.
        catalog(BoardWatchCatalog): The catalogue of the watch, which gives the mark of the engine.
        logger (Logger): The logger of the class.

    Notes:
        - **A comment is answered once**: a marked answer already in its thread is not posted again.
        - No thread is resolved, and no comment text is quoted nor logged.
    """

    ANSWER: ClassVar[str] = "{marker} Fixed in {commit}: the tests and the QA fleet passed."

    def __init__(self, host: GitHostAdapter, catalog: BoardWatchCatalog, logger: Optional[Logger] = None) -> None:
        """Create the answers.

        Args:
            host (GitHostAdapter): The Git host adapter.
            catalog(BoardWatchCatalog): The catalogue of the watch.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.host = host
        self.catalog = catalog
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _answered(self, comment: ReviewComment, thread: List[ReviewComment]) -> bool:
        """Tell whether a marked answer follows the comment in its thread.

        Args:
            comment (ReviewComment): The comment.
            thread (List[ReviewComment]): The comments of the pull request.

        Returns:
            bool: Whether it is answered.

        Notes:
            - A marked answer posted before the comment answers an earlier one, so it does not count.
        """
        self.logger.debug("Looking for an answer to comment %s.", comment.id)
        return any(
            other.id != comment.id
            and other.thread == comment.thread
            and other.posted_at >= comment.posted_at
            and self.catalog.own_marker in other.body
            for other in thread
        )

    async def _read(self, number: int) -> List[ReviewComment]:
        """Read the comments of a pull request, none when the host does not give them.

        Args:
            number (int): The number of the pull request.

        Returns:
            List[ReviewComment]: The comments.
        """
        try:
            comments = await self.host.review_comments(number)
        except SEGitHostError as error:
            self.logger.warning("Reading the comments of %d failed: %s.", number, type(error).__name__)
            return []
        if isinstance(comments, Degradation):
            self.logger.warning("The host does not give the comments of pull request %d.", number)
            return []
        self.logger.debug("Read %d comments of pull request %d.", len(comments), number)
        return comments

    async def _reply(self, number: int, comment: ReviewComment, commit: str) -> bool:
        """Post the answer to one comment.

        Args:
            number (int): The number of the pull request.
            comment (ReviewComment): The comment answered.
            commit (str): The commit that fixes it.

        Returns:
            bool: Whether the answer is posted.
        """
        try:
            reply = await self.host.reply_to_comment(number, comment, self.body(commit))
        except SEGitHostError as error:
            self.logger.warning("Answering comment %s failed: %s.", comment.id, type(error).__name__)
            return False
        if isinstance(reply, Degradation):
            self.logger.warning("The host did not take the answer to comment %s.", comment.id)
            return False
        self.logger.info("Answered comment %s.", comment.id)
        return True

    async def _answer_one(self, number: int, pushed: WatchedComment, found: List[ReviewComment]) -> WatchedComment:
        """Answer one pushed comment, unless it already is.

        Args:
            number (int): The number of the pull request.
            pushed (WatchedComment): The comment whose fix is pushed.
            found (List[ReviewComment]): The comments read from the host.

        Returns:
            WatchedComment: The comment, answered when an answer is in its thread.
        """
        comment = next((other for other in found if other.id == pushed.id), None)
        if comment is None or pushed.fix_sha is None:
            self.logger.warning("Comment %s cannot be answered, its text or its fix being unknown.", pushed.id)
            return pushed
        if not self._answered(comment, found) and not await self._reply(number, comment, pushed.fix_sha):
            return pushed
        self.logger.debug("Comment %s is answered.", pushed.id)
        return pushed.model_copy(update={"outcome": CommentOutcome.ANSWERED})

    ############################
    # Publicly Exposed Methods #
    ############################

    def body(self, commit: str) -> str:
        """Give the text of the answer for a fix.

        Args:
            commit (str): The commit that fixes the comment.

        Returns:
            str: The text, with the mark of the engine.
        """
        return self.ANSWER.format(marker=self.catalog.own_marker, commit=commit)

    async def answer(self, watch: PullRequestWatch) -> PullRequestWatch:
        """Answer each pushed comment of the current round.

        Args:
            watch (PullRequestWatch): The watched pull request.

        Returns:
            PullRequestWatch: The watch with the answered comments marked, unchanged when it has no round.
        """
        in_round = watch.round.comments if watch.round is not None else []
        due = [c.id for c in watch.comments if c.id in in_round and c.outcome == CommentOutcome.PUSHED]
        if not due:
            self.logger.debug("Pull request %d has no comment to answer.", watch.number)
            return watch
        found = await self._read(watch.number)
        comments: List[WatchedComment] = []
        for comment in watch.comments:
            comments.append(await self._answer_one(watch.number, comment, found) if comment.id in due else comment)
        self.logger.info("Handled the answers of pull request %d.", watch.number)
        return watch.model_copy(update={"comments": comments})

from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import Dict, List, Optional, Union

# First-party imports
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import SEGitHostError, SEGitHostUnreachableError
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from tests.module.board.watch.watch.fake.host import WatchHost


class AnswerHost(WatchHost):
    """A recording host whose replies can be made to fail for set comments."""

    def __init__(self) -> None:
        super().__init__()
        self.failing: Dict[str, bool] = {}

    def add(self, number: int, comment_id: str, body: str, thread: Optional[str] = None) -> None:
        comment = ReviewComment(
            id=comment_id,
            author="ben-stone",
            body=body,
            thread=thread or f"thread-{comment_id}",
            posted_at=datetime(2026, 12, 1, tzinfo=UTC),
        )
        self.comments[number] = [*self.comments.get(number, []), comment]

    def fail_reply(self, comment_id: str, degraded: bool) -> None:
        self.failing[comment_id] = degraded

    def replies(self, number: int) -> List[ReviewComment]:
        return [comment for comment in self.comments.get(number, []) if comment.id.startswith("reply-")]

    async def reply_to_comment(
        self, number: int, comment: ReviewComment, body: str
    ) -> Union[ReviewComment, Degradation]:
        if comment.id not in self.failing:
            return await super().reply_to_comment(number, comment, body)
        self._record("reply_to_comment", number, comment.id)
        if self.failing[comment.id]:
            return Degradation(
                operation="reply_to_comment", reason="The host does not answer.", instead="Try again later."
            )
        error: SEGitHostError = SEGitHostUnreachableError(
            self.ID, "reply_to_comment", "The host cannot be reached.", "Try again later."
        )
        raise error

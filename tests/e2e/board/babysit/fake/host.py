from __future__ import annotations

# Standard library imports
from typing import Dict, List, Union

# First-party imports
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from tests.module.board.watch.watch.fake.host import WatchHost


class RecordingHost(WatchHost):
    """The host of the watch tests, whose branch can move while a fix is pushed and whose replies can fail.

    ``moves`` names a head per pull request that the host gives from the next ``get_pull_request`` on, which is
    the call the push makes just before it writes.
    """

    def __init__(self) -> None:
        super().__init__()
        self.moves: Dict[int, str] = {}
        self.reply_down = False

    def answers(self, number: int, comment_id: str) -> List[ReviewComment]:
        return [
            found
            for found in self.comments[number]
            if found.thread == comment_id and found.id != comment_id and found.author == "fake-person"
        ]

    async def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        if number in self.moves:
            self.pulls[number] = self.pulls[number].model_copy(update={"head_commit": self.moves[number]})
        return await super().get_pull_request(number)

    async def reply_to_comment(
        self, number: int, comment: ReviewComment, body: str
    ) -> Union[ReviewComment, Degradation]:
        if self.reply_down:
            self._record("reply_to_comment", number, comment.id)
            return Degradation(operation="reply_to_comment", reason="The host does not answer.", instead="Retry.")
        return await super().reply_to_comment(number, comment, body)

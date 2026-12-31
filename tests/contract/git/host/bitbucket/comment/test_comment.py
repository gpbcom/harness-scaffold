from __future__ import annotations

# Standard library imports
import asyncio
import logging
from datetime import UTC, datetime
from typing import Callable, ClassVar, List, Optional, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import SEGitHostRefusedError
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from tests.contract.git.host.bitbucket.fake.adapter.adapter import RecordedBitbucketHost
from tests.contract.git.host.bitbucket.fake.server.server import RecordedBitbucketServer


class TestBitbucketComment:
    COMMENTS: ClassVar[str] = "/repositories/acme/demo/pullrequests/1/comments"

    def _read(self, host: RecordedBitbucketHost, since: Optional[datetime] = None) -> List[ReviewComment]:
        comments = asyncio.run(host.review_comments(1, since))
        assert isinstance(comments, list)
        return comments

    def _answered(self) -> ReviewComment:
        return ReviewComment(
            id="102",
            author="ada",
            body="To what?",
            path="src/app.py",
            line=12,
            thread="101",
            posted_at=datetime(2025, 3, 1, 10, 30, tzinfo=UTC),
        )

    def _posted(self, value: Union[ReviewComment, Degradation]) -> ReviewComment:
        assert isinstance(value, ReviewComment)
        return value

    def test_every_page_is_read_and_the_comments_are_sorted_by_the_time_they_were_posted(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        server = serve("comment")

        comments = self._read(RecordedBitbucketHost(git_config))

        assert [comment.id for comment in comments] == ["105", "100", "101", "102", "104", "106"]
        assert [(call["method"], call["path"], call["query"]) for call in server.received] == [
            ("GET", self.COMMENTS, {}),
            ("GET", self.COMMENTS, {"page": "2"}),
        ]

    def test_an_inline_comment_comes_back_with_its_author_body_file_line_thread_and_time(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        serve("comment")

        comments = {comment.id: comment for comment in self._read(RecordedBitbucketHost(git_config))}

        assert comments["101"] == ReviewComment(
            id="101",
            author="grace",
            body="Rename this variable.",
            path="src/app.py",
            line=12,
            thread="101",
            posted_at=datetime(2025, 3, 1, 10, 0, tzinfo=UTC),
            edited=False,
            changed_at=None,
        )

    @pytest.mark.parametrize(
        ("identifier", "path", "line"),
        [("100", None, None), ("105", "src/old.py", 7), ("106", "src/app.py", None)],
        ids=["not-inline", "removed-line", "whole-file"],
    )
    def test_the_file_and_the_line_of_a_comment_are_those_the_host_gives(
        self,
        git_config: GitConfig,
        serve: Callable[[str], RecordedBitbucketServer],
        identifier: str,
        path: Optional[str],
        line: Optional[int],
    ) -> None:
        serve("comment")

        comments = {comment.id: comment for comment in self._read(RecordedBitbucketHost(git_config))}

        assert (comments[identifier].path, comments[identifier].line) == (path, line)

    def test_the_thread_of_a_reply_is_the_root_of_its_parent_chain_even_across_pages(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        serve("comment")

        threads = {comment.id: comment.thread for comment in self._read(RecordedBitbucketHost(git_config))}

        assert threads == {"100": "100", "101": "101", "102": "101", "104": "101", "105": "105", "106": "106"}

    def test_only_an_edited_comment_is_marked_edited_with_the_time_it_changed(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        serve("comment")

        comments = self._read(RecordedBitbucketHost(git_config))

        assert [(comment.id, comment.changed_at) for comment in comments if comment.edited] == [
            ("105", datetime(2025, 3, 3, 8, 0, tzinfo=UTC))
        ]
        assert all(comment.changed_at is None for comment in comments if not comment.edited)

    def test_a_deleted_comment_is_skipped(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        serve("comment")

        comments = self._read(RecordedBitbucketHost(git_config))

        assert "103" not in [comment.id for comment in comments]

    @pytest.mark.parametrize(
        "since",
        [datetime(2025, 3, 1, 12, 0, tzinfo=UTC), datetime(2025, 3, 1, 12, 0)],
        ids=["aware", "naive-read-as-utc"],
    )
    def test_since_keeps_the_comments_posted_or_changed_at_or_after_the_time(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer], since: datetime
    ) -> None:
        serve("comment")

        comments = self._read(RecordedBitbucketHost(git_config), since)

        assert [comment.id for comment in comments] == ["105", "104", "106"]

    def test_a_reply_is_posted_under_the_comment_and_stays_in_its_thread(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        server = serve("comment")

        posted = self._posted(
            asyncio.run(RecordedBitbucketHost(git_config).reply_to_comment(1, self._answered(), "Fixed."))
        )

        assert [(call["method"], call["path"], call["body"]) for call in server.received] == [
            ("POST", self.COMMENTS, {"content": {"raw": "Fixed."}, "parent": {"id": 102}})
        ]
        assert (posted.id, posted.author, posted.body, posted.thread) == ("107", "demo-user", "Fixed.", "101")

    def test_a_reply_never_resolves_the_thread(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        server = serve("comment")

        asyncio.run(RecordedBitbucketHost(git_config).reply_to_comment(1, self._answered(), "Fixed."))

        assert not [call for call in server.received if str(call["path"]).endswith("/resolve")]
        assert [call["method"] for call in server.received] == ["POST"]

    def test_a_reply_the_host_refuses_raises_the_refused_error(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        server = serve("comment")
        host = RecordedBitbucketHost(git_config)

        with pytest.raises(SEGitHostRefusedError) as raised:
            asyncio.run(host.reply_to_comment(2, self._answered(), "Fixed."))

        assert raised.value.adapter_id == "bitbucket"
        assert len(server.received) == 1

    def test_the_token_is_in_no_answer_log_or_error(
        self,
        git_config: GitConfig,
        serve: Callable[[str], RecordedBitbucketServer],
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        caplog.set_level(logging.DEBUG)
        server = serve("comment")
        host = RecordedBitbucketHost(git_config)
        comments = self._read(host)
        posted = self._posted(asyncio.run(host.reply_to_comment(1, self._answered(), "Fixed.")))

        with pytest.raises(SEGitHostRefusedError) as raised:
            asyncio.run(host.reply_to_comment(2, self._answered(), "Fixed."))

        headers = server.received[0]["headers"]
        assert isinstance(headers, dict)
        assert headers["Authorization"] == f"Bearer {RecordedBitbucketHost.TOKEN}"
        texts = [repr(comments), repr(posted), str(raised.value), raised.value.cause, raised.value.action, caplog.text]
        assert all(RecordedBitbucketHost.TOKEN not in text for text in texts)

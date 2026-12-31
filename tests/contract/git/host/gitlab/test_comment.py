from __future__ import annotations

# Standard library imports
import asyncio
import json
import logging
from datetime import UTC, datetime
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.gitlab.gitlab import GitLabAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller, GitHostCapability
from hscaffold.model.extension.adapter.git.exception import SEGitHostRefusedError
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from tests.contract.git.host.gitlab.recorded.server import RecordedGitLab

DISCUSSIONS = "/api/v4/projects/hscaffold%2Fdemo/merge_requests/7/discussions"


class TestGitLabComment:
    def _comments(self, config: GitConfig) -> List[ReviewComment]:
        answer = asyncio.run(GitLabAdapter(config, GitCaller.AGENT).review_comments(7))
        assert isinstance(answer, list)
        return answer

    def test_the_adapter_names_the_review_comments_capability(self) -> None:
        assert GitHostCapability.REVIEW_COMMENTS in GitLabAdapter.CAPABILITIES

    def test_every_page_is_read_and_system_notes_are_skipped(
        self, comments_config: GitConfig, recorded_comments: RecordedGitLab, gitlab_token: str
    ) -> None:
        comments = self._comments(comments_config)

        assert [comment.id for comment in comments] == ["304", "305", "301", "302"]
        assert [request.split("?")[0] for request in recorded_comments.received] == [f"GET {DISCUSSIONS}"] * 2
        assert recorded_comments.unmatched == []

    def test_an_inline_comment_has_its_author_file_line_thread_and_time(
        self, comments_config: GitConfig, gitlab_token: str
    ) -> None:
        found = {comment.id: comment for comment in self._comments(comments_config)}

        assert found["301"] == ReviewComment(
            id="301",
            author="alice",
            body="Rename this variable.",
            path="src/app.py",
            line=12,
            thread="1a1a1a",
            posted_at=datetime(2026, 1, 2, 9, 0, 0, tzinfo=UTC),
        )

    def test_a_reply_is_in_the_thread_of_its_discussion(self, comments_config: GitConfig, gitlab_token: str) -> None:
        found = {comment.id: comment for comment in self._comments(comments_config)}

        assert (found["302"].author, found["302"].thread) == ("bob", found["301"].thread)

    def test_an_edited_comment_is_marked_with_the_time_of_its_change(
        self, comments_config: GitConfig, gitlab_token: str
    ) -> None:
        found = {comment.id: comment for comment in self._comments(comments_config)}

        assert (found["304"].edited, found["304"].path, found["304"].line) == (True, None, None)
        assert found["304"].changed_at == datetime(2026, 1, 3, 12, 0, 0, tzinfo=UTC)
        assert (found["305"].edited, found["305"].path, found["305"].line) == (False, "src/old.py", None)

    @pytest.mark.parametrize(
        ("since", "expected"),
        [
            (datetime(2026, 1, 2, 9, 30, tzinfo=UTC), ["304", "302"]),
            (datetime(2026, 1, 2, 10, 0, tzinfo=UTC), ["304", "302"]),
            (datetime(2026, 1, 2, 10, 0), ["304", "302"]),
            (datetime(2026, 1, 4, tzinfo=UTC), []),
        ],
    )
    def test_only_the_comments_posted_or_changed_since_a_time_are_given(
        self, since: datetime, expected: List[str], comments_config: GitConfig, gitlab_token: str
    ) -> None:
        answer = asyncio.run(GitLabAdapter(comments_config, GitCaller.AGENT).review_comments(7, since))

        assert isinstance(answer, list)
        assert [comment.id for comment in answer] == expected

    def test_a_reply_is_posted_to_the_discussion_and_never_resolves_it(
        self, comments_config: GitConfig, recorded_comments: RecordedGitLab, gitlab_token: str
    ) -> None:
        adapter = GitLabAdapter(comments_config, GitCaller.AGENT)
        comment = self._comments(comments_config)[2]
        read = len(recorded_comments.received)

        reply = asyncio.run(adapter.reply_to_comment(7, comment, "Fixed in the next commit."))

        assert isinstance(reply, ReviewComment)
        assert (reply.id, reply.author, reply.thread, reply.body) == (
            "306",
            "demo-bot",
            "1a1a1a",
            "Fixed in the next commit.",
        )
        assert recorded_comments.received[read:] == [f"POST {DISCUSSIONS}/1a1a1a/notes"]
        assert json.loads(recorded_comments.bodies[-1]) == {"body": "Fixed in the next commit."}
        assert recorded_comments.unmatched == []

    def test_a_reply_the_host_refuses_is_a_refused_error(self, comments_config: GitConfig, gitlab_token: str) -> None:
        adapter = GitLabAdapter(comments_config, GitCaller.AGENT)
        comment = self._comments(comments_config)[1]

        with pytest.raises(SEGitHostRefusedError) as raised:
            asyncio.run(adapter.reply_to_comment(7, comment, "Done."))

        assert raised.value.adapter_id == "gitlab"
        assert raised.value.operation == "reply_to_comment"

    def test_the_token_is_in_no_answer_no_log_record_and_no_error(
        self,
        comments_config: GitConfig,
        recorded_comments: RecordedGitLab,
        gitlab_token: str,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        caplog.set_level(logging.DEBUG)
        adapter = GitLabAdapter(comments_config, GitCaller.AGENT)
        comments = self._comments(comments_config)
        reply = asyncio.run(adapter.reply_to_comment(7, comments[2], "Fixed in the next commit."))
        assert isinstance(reply, ReviewComment)
        with pytest.raises(SEGitHostRefusedError) as raised:
            asyncio.run(adapter.reply_to_comment(7, comments[1], "Done."))
        error = raised.value
        texts = [comment.model_dump_json() for comment in [*comments, reply]]
        texts.extend([str(error), repr(error), error.cause, error.action])
        texts.extend(record.getMessage() for record in caplog.records)
        texts.extend([*recorded_comments.received, *recorded_comments.bodies])

        assert gitlab_token not in "\n".join(texts)
        assert recorded_comments.tokens
        assert all(token == gitlab_token for token in recorded_comments.tokens)

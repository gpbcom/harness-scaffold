from __future__ import annotations

# Standard library imports
import asyncio
import logging
from datetime import UTC, datetime, timedelta, timezone
from typing import Dict, Iterator, List, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.github.github import GitHubAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostNotFoundError, SEGitHostRefusedError
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from tests.contract.git.host.github.replay.server import GitHubReplay

REPO = "/api/v3/repos/octo/demo"


class TestGitHubComment:
    @pytest.fixture
    def replay(self) -> Iterator[GitHubReplay]:
        server = GitHubReplay(GitHubReplay.load("comment"))
        server.listen()
        yield server
        server.close()

    @pytest.fixture
    def adapter(self, github_class: Type[GitHubAdapter], git_config: GitConfig, token: str) -> GitHubAdapter:
        return github_class(git_config, GitCaller.AGENT)

    def _listed(self, adapter: GitHubAdapter, since: Optional[datetime] = None) -> List[ReviewComment]:
        answer = asyncio.run(adapter.review_comments(1, since))
        assert isinstance(answer, list)
        return answer

    def _by_id(self, adapter: GitHubAdapter) -> Dict[str, ReviewComment]:
        return {comment.id: comment for comment in self._listed(adapter)}

    def _sent(self, replay: GitHubReplay, method: str) -> List[Dict[str, JsonValue]]:
        return [request for request in replay.requests if request["method"] == method]

    def test_the_inline_and_conversation_comments_are_listed_in_the_order_they_were_posted(
        self, adapter: GitHubAdapter, replay: GitHubReplay
    ) -> None:
        assert [comment.id for comment in self._listed(adapter)] == ["104", "103", "101", "102", "201"]
        assert [request["path"] for request in replay.requests] == [
            f"{REPO}/pulls/1/comments",
            f"{REPO}/issues/1/comments",
        ]
        assert replay.unmatched == []

    def test_an_inline_comment_gives_its_author_body_place_thread_and_time(
        self, adapter: GitHubAdapter, replay: GitHubReplay
    ) -> None:
        assert self._by_id(adapter)["101"] == ReviewComment(
            id="101",
            author="ada",
            body="Rename this variable.",
            path="src/demo.py",
            line=12,
            thread="101",
            posted_at=datetime(2026, 1, 2, 10, tzinfo=UTC),
        )
        assert replay.unmatched == []

    def test_a_reply_belongs_to_the_thread_of_the_comment_it_answers(
        self, adapter: GitHubAdapter, replay: GitHubReplay
    ) -> None:
        assert self._by_id(adapter)["102"].thread == "101"
        assert replay.unmatched == []

    def test_a_comment_changed_after_it_was_posted_is_marked_edited(
        self, adapter: GitHubAdapter, replay: GitHubReplay
    ) -> None:
        comments = self._by_id(adapter)
        assert (comments["103"].edited, comments["103"].changed_at) == (True, datetime(2026, 1, 2, 13, tzinfo=UTC))
        assert (comments["101"].edited, comments["101"].changed_at) == (False, None)
        assert replay.unmatched == []

    def test_an_outdated_comment_keeps_its_path_and_has_no_line(
        self, adapter: GitHubAdapter, replay: GitHubReplay
    ) -> None:
        outdated = self._by_id(adapter)["104"]
        assert (outdated.path, outdated.line) == ("src/demo.py", None)
        assert replay.unmatched == []

    def test_a_conversation_comment_has_no_path_or_line_and_is_its_own_thread(
        self, adapter: GitHubAdapter, replay: GitHubReplay
    ) -> None:
        conversation = self._by_id(adapter)["201"]
        assert (conversation.author, conversation.body) == ("linus", "Please add a test.")
        assert (conversation.path, conversation.line, conversation.thread) == (None, None, "201")
        assert replay.unmatched == []

    @pytest.mark.parametrize(
        "since",
        [
            datetime(2026, 1, 2, 11, tzinfo=UTC),
            datetime(2026, 1, 2, 13, tzinfo=timezone(timedelta(hours=2))),
        ],
    )
    def test_since_keeps_the_comments_posted_or_changed_at_or_after_it(
        self, adapter: GitHubAdapter, replay: GitHubReplay, since: datetime
    ) -> None:
        assert [comment.id for comment in self._listed(adapter, since)] == ["103", "102", "201"]
        queries = [request["query"] for request in replay.requests]
        assert len(queries) == 2
        for query in queries:
            assert isinstance(query, dict)
            assert query["since"] == "2026-01-02T11:00:00Z"
        assert replay.unmatched == []

    def test_without_since_no_since_is_asked(self, adapter: GitHubAdapter, replay: GitHubReplay) -> None:
        self._listed(adapter)
        for request in replay.requests:
            query = request["query"]
            assert isinstance(query, dict)
            assert "since" not in query
        assert replay.unmatched == []

    @pytest.mark.parametrize("answered", ["101", "102"])
    def test_a_reply_to_an_inline_comment_goes_to_the_first_comment_of_its_thread(
        self, adapter: GitHubAdapter, replay: GitHubReplay, answered: str
    ) -> None:
        reply = asyncio.run(adapter.reply_to_comment(1, self._by_id(adapter)[answered], "Renamed."))
        assert isinstance(reply, ReviewComment)
        assert (reply.id, reply.author, reply.body, reply.thread) == ("301", "octocat", "Renamed.", "101")
        assert [(request["path"], request["body"]) for request in self._sent(replay, "POST")] == [
            (f"{REPO}/pulls/1/comments/101/replies", {"body": "Renamed."})
        ]
        assert replay.unmatched == []

    def test_a_reply_to_a_conversation_comment_is_a_new_conversation_comment(
        self, adapter: GitHubAdapter, replay: GitHubReplay
    ) -> None:
        reply = asyncio.run(adapter.reply_to_comment(1, self._by_id(adapter)["201"], "Test added."))
        assert isinstance(reply, ReviewComment)
        assert (reply.id, reply.path, reply.thread) == ("302", None, "201")
        assert [(request["path"], request["body"]) for request in self._sent(replay, "POST")] == [
            (f"{REPO}/issues/1/comments", {"body": "Test added."})
        ]
        assert replay.unmatched == []

    def test_a_reply_never_resolves_a_thread(self, adapter: GitHubAdapter, replay: GitHubReplay) -> None:
        comments = self._by_id(adapter)
        asyncio.run(adapter.reply_to_comment(1, comments["101"], "Renamed."))
        asyncio.run(adapter.reply_to_comment(1, comments["201"], "Test added."))
        assert {request["method"] for request in replay.requests} == {"GET", "POST"}
        assert not any("graphql" in str(request["path"]) for request in replay.requests)
        assert replay.unmatched == []

    def test_a_reply_the_host_refuses_is_a_refused_error(self, adapter: GitHubAdapter, replay: GitHubReplay) -> None:
        outdated = self._by_id(adapter)["104"]
        with pytest.raises(SEGitHostRefusedError) as raised:
            asyncio.run(adapter.reply_to_comment(1, outdated, "Done."))
        assert raised.value.adapter_id == "github"
        assert replay.unmatched == []

    def test_the_comments_of_a_missing_pull_request_are_not_found(
        self, adapter: GitHubAdapter, replay: GitHubReplay
    ) -> None:
        with pytest.raises(SEGitHostNotFoundError):
            asyncio.run(adapter.review_comments(99))
        assert replay.unmatched == []

    def test_a_reply_on_a_missing_pull_request_is_not_found(self, adapter: GitHubAdapter, replay: GitHubReplay) -> None:
        comment = self._by_id(adapter)["101"]
        with pytest.raises(SEGitHostNotFoundError):
            asyncio.run(adapter.reply_to_comment(99, comment, "Done."))
        assert replay.unmatched == []

    def test_the_token_is_in_no_answer_log_line_or_error(
        self, adapter: GitHubAdapter, replay: GitHubReplay, token: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        comments = self._by_id(adapter)
        texts = [repr(comments), repr(asyncio.run(adapter.reply_to_comment(1, comments["101"], "Renamed.")))]
        with pytest.raises(SEGitHostRefusedError) as refused:
            asyncio.run(adapter.reply_to_comment(1, comments["104"], "Done."))
        with pytest.raises(SEGitHostNotFoundError) as missing:
            asyncio.run(adapter.review_comments(99))
        texts.extend([str(refused.value), str(missing.value)])
        assert token not in "\n".join(texts)
        assert all(token not in record.getMessage() for record in caplog.records)
        assert replay.unmatched == []

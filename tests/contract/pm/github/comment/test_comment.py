from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import Callable, Dict, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.pm.github.github import GitHubProjectAdapter
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)
from tests.contract.pm.github.recording.api import RecordedGitHubApi


class TestGitHubProjectAdapterComment:
    ENDPOINT = "/repos/octo-org/roadmap/issues/1/comments"

    def _calls(self, adapter: GitHubProjectAdapter) -> Dict[str, Callable[[str], None]]:
        def write(tool_id: str) -> None:
            asyncio.run(adapter.comment(tool_id, "A note."))

        def read(tool_id: str) -> None:
            asyncio.run(adapter.comments(tool_id))

        return {"comment": write, "comments": read}

    def test_a_written_comment_reads_back(
        self, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        issue_id = recorded_api.seed_issue("T1.01 A")
        body = "<!-- marker -->\n\n- `src/a.py`\n"
        assert asyncio.run(github_adapter.comment(issue_id, body)) is None
        assert recorded_api.comments(issue_id) == [body]
        assert asyncio.run(github_adapter.comments(issue_id)) == [body]

    def test_a_comment_is_posted_to_the_number_of_the_issue(
        self, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        recorded_api.seed_issue("T1.01 A")
        issue_id = recorded_api.seed_issue("T1.02 B")
        asyncio.run(github_adapter.comment(issue_id, "A note."))
        assert "POST /repos/octo-org/roadmap/issues/2/comments" in recorded_api.operations
        assert recorded_api.comments(issue_id) == ["A note."]

    def test_an_issue_without_comments_gives_an_empty_list(
        self, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        assert asyncio.run(github_adapter.comments(recorded_api.seed_issue("T1.01 A"))) == []

    def test_the_comments_come_oldest_first(
        self, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        issue_id = recorded_api.seed_issue("T1.01 A")
        recorded_api.seed_comment(issue_id, "zulu, written first")
        asyncio.run(github_adapter.comment(issue_id, "alpha, written second"))
        asyncio.run(github_adapter.comment(issue_id, "mike, written third"))
        assert asyncio.run(github_adapter.comments(issue_id)) == [
            "zulu, written first",
            "alpha, written second",
            "mike, written third",
        ]

    def test_a_comment_with_no_body_reads_as_an_empty_text(
        self, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        issue_id = recorded_api.seed_issue("T1.01 A")
        recorded_api.seed_comment(issue_id, None)
        assert asyncio.run(github_adapter.comments(issue_id)) == [""]

    @pytest.mark.parametrize(("count", "pages"), [(99, 1), (100, 2), (101, 2), (250, 3)])
    def test_the_comments_are_read_page_by_page_until_a_short_page(
        self, count: int, pages: int, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        issue_id = recorded_api.seed_issue("T1.01 A")
        bodies = [f"comment {index}" for index in range(count)]
        for body in bodies:
            recorded_api.seed_comment(issue_id, body)
        assert asyncio.run(github_adapter.comments(issue_id)) == bodies
        assert recorded_api.operations.count(f"GET {self.ENDPOINT}") == pages

    @pytest.mark.parametrize("operation", ["comment", "comments"])
    def test_an_unknown_issue_id_is_refused(
        self, operation: str, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        with pytest.raises(SEProjectToolRefusedError):
            self._calls(github_adapter)[operation]("I_missing")
        assert not any(name.endswith("/comments") for name in recorded_api.operations)

    @pytest.mark.parametrize("operation", ["comment", "comments"])
    @pytest.mark.parametrize("spared", [0, 1], ids=["the-issue-read", "the-comment-call"])
    @pytest.mark.parametrize(
        ("status", "error"),
        [
            (401, SEProjectToolUnauthorizedError),
            (422, SEProjectToolRefusedError),
            (500, SEProjectToolUnreachableError),
        ],
    )
    def test_a_failed_call_raises_the_error_of_its_status(
        self,
        operation: str,
        spared: int,
        status: int,
        error: Type[SEProjectToolError],
        github_adapter: GitHubProjectAdapter,
        recorded_api: RecordedGitHubApi,
    ) -> None:
        issue_id = recorded_api.seed_issue("T1.01 A")
        recorded_api.fail_next(status, '{"message": "No"}', after=spared)
        with pytest.raises(error):
            self._calls(github_adapter)[operation](issue_id)
        assert recorded_api.comments(issue_id) == []

    def test_a_written_comment_is_logged_at_info(
        self,
        github_adapter: GitHubProjectAdapter,
        recorded_api: RecordedGitHubApi,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        issue_id = recorded_api.seed_issue("T1.01 A")
        caplog.set_level(logging.DEBUG)
        asyncio.run(github_adapter.comment(issue_id, "A note."))
        adapter_logger = GitHubProjectAdapter.__module__
        assert any(record.name == adapter_logger and record.levelno == logging.INFO for record in caplog.records)

    def test_the_logs_never_hold_the_token(
        self,
        github_adapter: GitHubProjectAdapter,
        recorded_api: RecordedGitHubApi,
        token: str,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        issue_id = recorded_api.seed_issue("T1.01 A")
        caplog.set_level(logging.DEBUG)
        asyncio.run(github_adapter.comment(issue_id, "A note."))
        asyncio.run(github_adapter.comments(issue_id))
        recorded_api.fail_next(401, '{"message": "Bad credentials"}', after=1)
        with pytest.raises(SEProjectToolUnauthorizedError) as raised:
            asyncio.run(github_adapter.comments(issue_id))
        texts = [record.getMessage() for record in caplog.records]
        texts.extend(str(record.exc_info) for record in caplog.records)
        texts.append(str(raised.value))
        assert caplog.records
        assert all(token not in text for text in texts)

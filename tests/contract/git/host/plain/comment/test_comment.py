from __future__ import annotations

# Standard library imports
import asyncio
import logging
import socket
from datetime import UTC, datetime
from pathlib import Path
from typing import List, NoReturn, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment


class TestPlainComment:
    @pytest.fixture(autouse=True)
    def unconnected(self, monkeypatch: pytest.MonkeyPatch) -> None:
        def refuse(*arguments: Union[socket.socket, str, int, float, None]) -> NoReturn:
            raise AssertionError("The adapter opened a network connection.")

        monkeypatch.setattr(socket.socket, "connect", refuse)
        monkeypatch.setattr(socket.socket, "connect_ex", refuse)
        monkeypatch.setattr(socket, "create_connection", refuse)

    def _adapter(self, config: GitConfig, tmp_path: Path) -> PlainGitAdapter:
        return PlainGitAdapter(config, root=tmp_path / "missing", executable="no-such-git")

    def _comment(self) -> ReviewComment:
        return ReviewComment(id="1", author="someone", thread="1", posted_at=datetime(2026, 1, 1, tzinfo=UTC))

    def _answers(self, adapter: PlainGitAdapter) -> List[Union[List[ReviewComment], ReviewComment, Degradation]]:
        return [
            asyncio.run(adapter.review_comments(1)),
            asyncio.run(adapter.review_comments(1, since=datetime(2026, 1, 1, tzinfo=UTC))),
            asyncio.run(adapter.reply_to_comment(1, self._comment(), "Done.")),
        ]

    def test_the_comment_calls_answer_off_naming_the_operation_and_the_feature(
        self, plain_git_config: GitConfig, tmp_path: Path
    ) -> None:
        answers = self._answers(self._adapter(plain_git_config, tmp_path))

        operations = ["review_comments", "review_comments", "reply_to_comment"]
        for operation, answer in zip(operations, answers, strict=True):
            assert isinstance(answer, Degradation), operation
            assert answer.off is True
            assert answer.operation == operation
            assert "review-comments" in answer.reason
            assert answer.instead

    def test_review_comments_are_no_capability_of_plain_git(self, plain_git_config: GitConfig, tmp_path: Path) -> None:
        adapter = self._adapter(plain_git_config, tmp_path)

        assert adapter.describe().capabilities == []
        assert adapter.feature("review_comments") == "review-comments"
        assert adapter.feature("reply_to_comment") == "review-comments"

    def test_the_feature_is_logged_once_at_info_per_adapter_and_at_debug_after(
        self, plain_git_config: GitConfig, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)

        for _ in range(2):
            self._answers(self._adapter(plain_git_config, tmp_path))

        records = [record for record in caplog.records if "review-comments" in record.getMessage()]
        assert [record.levelno for record in records] == [logging.INFO, logging.DEBUG, logging.DEBUG] * 2
        assert [record for record in caplog.records if record.levelno >= logging.WARNING] == []

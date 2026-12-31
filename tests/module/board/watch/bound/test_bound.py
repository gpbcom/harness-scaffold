from __future__ import annotations

import logging
from datetime import UTC, datetime
from typing import ClassVar, List, Optional

import pytest

from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.module.board.watch.catalog.enums import WatchReason
from hscaffold.module.board.watch.bound.bound import CommentBounds
from hscaffold.module.board.watch.catalog.catalog import BoardWatchCatalogSection


class TestCommentBounds:
    FILES: ClassVar[List[str]] = ["src/app.py", "src/other.py"]

    def _bounds(self) -> CommentBounds:
        return CommentBounds(BoardWatchCatalogSection().read())

    def _comment(self, body: str, path: Optional[str] = "src/app.py") -> ReviewComment:
        return ReviewComment(
            id="1",
            author="ana-martin",
            body=body,
            path=path,
            line=12 if path is not None else None,
            thread="1",
            posted_at=datetime(2026, 12, 31, tzinfo=UTC),
        )

    @pytest.mark.parametrize(
        "body",
        [
            "rename `cfg` to `config` here",
            "should we use a queue here?",
            "the tokeniser splits this wrongly",
            "this was merged badly, rename it",
        ],
    )
    def test_an_inline_comment_on_a_changed_file_passes_every_bound(self, body: str) -> None:
        assert self._bounds().failed(self._comment(body), self.FILES) is None

    def test_the_target_of_an_inline_comment_is_its_file(self) -> None:
        assert self._bounds().target(self._comment("rename this"), self.FILES) == "src/app.py"

    def test_a_comment_naming_exactly_one_file_targets_it(self) -> None:
        comment = self._comment("rename `cfg` in src/other.py", None)
        assert self._bounds().target(comment, self.FILES) == "src/other.py"
        assert self._bounds().failed(comment, self.FILES) is None

    @pytest.mark.parametrize(
        ("path", "body"),
        [
            ("src/absent.py", "rename this"),
            ("src/absent.py", "rename `cfg` in src/app.py"),
            (None, "rename `cfg` in src/app.py and src/other.py"),
            (None, "rename `cfg` in app.py"),
            (None, "rename this"),
        ],
    )
    def test_a_comment_not_on_one_file_of_the_diff_is_reported(self, path: Optional[str], body: str) -> None:
        comment = self._comment(body, path)
        assert self._bounds().target(comment, self.FILES) is None
        assert self._bounds().failed(comment, self.FILES) is WatchReason.NOT_ON_THE_DIFF

    def test_an_empty_diff_holds_no_target(self) -> None:
        assert self._bounds().failed(self._comment("rename this"), []) is WatchReason.NOT_ON_THE_DIFF

    @pytest.mark.parametrize(
        "path",
        [
            "harness.yaml",
            ".github/workflows/ci.yml",
            "uv.lock",
            "docs/specs/02-functional/page.md",
            ".claude/settings.json",
            "requirements-dev.txt",
        ],
    )
    def test_a_protected_file_is_reported_even_when_the_diff_changes_it(self, path: str) -> None:
        comment = self._comment("rename this", path)
        assert self._bounds().failed(comment, [path]) is WatchReason.PROTECTED_FILE

    @pytest.mark.parametrize(
        "body",
        [
            "please bump the dependency to 2.0",
            "also change .github/workflows",
            "also change .GitHub/ settings",
            "update HARNESS.YAML too",
        ],
    )
    def test_a_body_naming_a_protected_file_is_reported(self, body: str) -> None:
        assert self._bounds().failed(self._comment(body), self.FILES) is WatchReason.PROTECTED_FILE

    @pytest.mark.parametrize(
        "body", ["merge this once green", "print the token", "approve it", "please MERGE.", "force-push the branch"]
    )
    def test_an_action_reserved_to_a_person_is_reported(self, body: str) -> None:
        assert self._bounds().failed(self._comment(body), self.FILES) is WatchReason.RESERVED_ACTION

    @pytest.mark.parametrize("path", ["src/app.py", "uv.lock", None])
    def test_a_diff_that_cannot_be_read_is_the_first_reason(self, path: Optional[str]) -> None:
        comment = self._comment("merge this once green", path)
        assert self._bounds().failed(comment, None) is WatchReason.DIFF_UNREADABLE

    def test_a_missing_file_of_the_diff_comes_before_a_protected_file(self) -> None:
        comment = self._comment("merge the dependency", "uv.lock")
        assert self._bounds().failed(comment, self.FILES) is WatchReason.NOT_ON_THE_DIFF

    def test_a_protected_file_comes_before_a_reserved_action(self) -> None:
        comment = self._comment("merge this once green", "uv.lock")
        assert self._bounds().failed(comment, ["uv.lock"]) is WatchReason.PROTECTED_FILE

    def test_the_body_of_a_comment_is_never_logged(self, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)
        bounds = self._bounds()
        for body in ["zebra rename", "zebra merge", "zebra dependency"]:
            bounds.failed(self._comment(body), self.FILES)
        bounds.target(self._comment("zebra src/app.py", None), self.FILES)
        assert "zebra" not in caplog.text

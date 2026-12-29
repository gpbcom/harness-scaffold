from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.extension.adapter.git.review.comment.exception import (
    SEReviewCommentInvalidAuthor,
    SEReviewCommentInvalidBody,
    SEReviewCommentInvalidChangedAt,
    SEReviewCommentInvalidEdited,
    SEReviewCommentInvalidId,
    SEReviewCommentInvalidLine,
    SEReviewCommentInvalidPath,
    SEReviewCommentInvalidPostedAt,
    SEReviewCommentInvalidThread,
    SEReviewCommentLineWithoutPath,
)


class TestReviewComment:
    REQUIRED: ClassVar[Dict[str, str]] = {
        "id": "101",
        "author": "octocat",
        "thread": "101",
        "posted_at": "2026-12-01T10:30:00+00:00",
    }

    def test_defaults(self) -> None:
        comment = ReviewComment.model_validate(self.REQUIRED)
        assert comment.body == ""
        assert comment.path is None
        assert comment.line is None
        assert comment.edited is False
        assert comment.changed_at is None
        assert comment.posted_at == datetime(2026, 12, 1, 10, 30, tzinfo=UTC)
        assert ReviewComment.LINE_MIN == 1

    def test_full_valid_construction(self) -> None:
        posted_at = datetime(2026, 12, 1, 10, 30, tzinfo=UTC)
        comment = ReviewComment(
            id=" 102 ",
            author=" octocat ",
            body="Please rename this.",
            path=" src/app.py ",
            line=1,
            thread=" 101 ",
            posted_at=posted_at,
            edited=True,
            changed_at=datetime(2026, 12, 2, 8, 0, tzinfo=UTC),
        )
        assert comment.id == "102"
        assert comment.author == "octocat"
        assert comment.body == "Please rename this."
        assert comment.path == "src/app.py"
        assert comment.line == 1
        assert comment.thread == "101"
        assert comment.posted_at == posted_at
        assert comment.edited is True
        assert comment.changed_at == datetime(2026, 12, 2, 8, 0, tzinfo=UTC)

    def test_none_becomes_the_default(self) -> None:
        comment = ReviewComment.model_validate(
            {**self.REQUIRED, "body": None, "path": None, "line": None, "edited": None, "changed_at": None}
        )
        assert comment.body == ""
        assert comment.path is None
        assert comment.line is None
        assert comment.edited is False
        assert comment.changed_at is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", None, SEReviewCommentInvalidId),
            ("id", "", SEReviewCommentInvalidId),
            ("id", "  ", SEReviewCommentInvalidId),
            ("id", True, SEReviewCommentInvalidId),
            ("id", 1.5, SEReviewCommentInvalidId),
            ("author", None, SEReviewCommentInvalidAuthor),
            ("author", "  ", SEReviewCommentInvalidAuthor),
            ("author", 5, SEReviewCommentInvalidAuthor),
            ("body", 5, SEReviewCommentInvalidBody),
            ("body", ["text"], SEReviewCommentInvalidBody),
            ("path", "  ", SEReviewCommentInvalidPath),
            ("path", 5, SEReviewCommentInvalidPath),
            ("line", 0, SEReviewCommentInvalidLine),
            ("line", True, SEReviewCommentInvalidLine),
            ("line", "3", SEReviewCommentInvalidLine),
            ("line", 1.5, SEReviewCommentInvalidLine),
            ("thread", None, SEReviewCommentInvalidThread),
            ("thread", "  ", SEReviewCommentInvalidThread),
            ("thread", True, SEReviewCommentInvalidThread),
            ("thread", 1.5, SEReviewCommentInvalidThread),
            ("posted_at", None, SEReviewCommentInvalidPostedAt),
            ("posted_at", "yesterday", SEReviewCommentInvalidPostedAt),
            ("posted_at", 5, SEReviewCommentInvalidPostedAt),
            ("edited", "yes", SEReviewCommentInvalidEdited),
            ("edited", 1, SEReviewCommentInvalidEdited),
            ("changed_at", "yesterday", SEReviewCommentInvalidChangedAt),
            ("changed_at", 5, SEReviewCommentInvalidChangedAt),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: Optional[Union[str, int, float, List[str]]], exception: type
    ) -> None:
        with pytest.raises(exception):
            ReviewComment.model_validate({**self.REQUIRED, "path": "src/app.py", field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ReviewComment.model_validate({**self.REQUIRED, "colour": "red"})

    def test_round_trip(self) -> None:
        comment = ReviewComment.model_validate(
            {
                **self.REQUIRED,
                "body": "Fine.",
                "path": "src/app.py",
                "line": 7,
                "edited": True,
                "changed_at": "2026-12-02T08:00:00+00:00",
            }
        )
        dumped = comment.model_dump(mode="json")
        assert dumped["id"] == "101"
        assert dumped["line"] == 7
        assert ReviewComment.model_validate(dumped) == comment

    @pytest.mark.parametrize("field", ["id", "thread"])
    def test_an_int_identifier_becomes_its_text(self, field: str) -> None:
        comment = ReviewComment.model_validate({**self.REQUIRED, field: 2048})
        assert getattr(comment, field) == "2048"

    @pytest.mark.parametrize("body", ["", "  indented\n\ntrailing  \n"])
    def test_the_body_is_kept_as_written(self, body: str) -> None:
        comment = ReviewComment.model_validate({**self.REQUIRED, "body": body})
        assert comment.body == body

    def test_a_line_without_a_path_is_refused(self) -> None:
        values: Dict[str, Union[str, int]] = {**self.REQUIRED, "line": 3}
        with pytest.raises(SEReviewCommentLineWithoutPath):
            ReviewComment.model_validate(values)

    def test_the_comment_is_frozen(self) -> None:
        comment = ReviewComment.model_validate(self.REQUIRED)
        with pytest.raises(ValidationError):
            comment.body = "Changed."

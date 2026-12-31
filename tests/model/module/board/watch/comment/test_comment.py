from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.watch.comment.comment import WatchedComment
from hscaffold.model.module.board.watch.comment.exception import (
    SEInvalidWatchedCommentException,
    SEWatchedCommentInvalidAllowed,
    SEWatchedCommentInvalidAuthor,
    SEWatchedCommentInvalidBodySha,
    SEWatchedCommentInvalidFixSha,
    SEWatchedCommentInvalidId,
    SEWatchedCommentInvalidLine,
    SEWatchedCommentInvalidOutcome,
    SEWatchedCommentInvalidPath,
    SEWatchedCommentInvalidReason,
    SEWatchedCommentInvalidVerdict,
    SEWatchedCommentLineWithoutPath,
    SEWatchedCommentVerdictMissing,
)
from hscaffold.model.module.board.watch.enums import CommentOutcome, CommentVerdict

BODY_SHA = "b5" * 32
VALID = {"id": "1744120", "author": "ana-martin", "allowed": True, "body-sha": BODY_SHA}


class TestWatchedComment:
    def test_defaults(self) -> None:
        comment = WatchedComment.model_validate(VALID)
        assert comment.id == "1744120"
        assert comment.author == "ana-martin"
        assert comment.allowed is True
        assert comment.body_sha == BODY_SHA
        assert comment.path is None
        assert comment.line is None
        assert comment.verdict is None
        assert comment.reason == ""
        assert comment.outcome == CommentOutcome.PENDING
        assert comment.fix_sha is None

    def test_full_valid_construction(self) -> None:
        comment = WatchedComment.model_validate(
            {
                "id": " 1744120 ",
                "author": " ana-martin ",
                "allowed": False,
                "path": " src/shop/cart.py ",
                "line": 1,
                "body_sha": BODY_SHA,
                "verdict": CommentVerdict.SIMPLE,
                "reason": " asks a rename ",
                "outcome": CommentOutcome.ANSWERED,
                "fix_sha": "0c7d2e9",
            }
        )
        assert comment.id == "1744120"
        assert comment.author == "ana-martin"
        assert comment.allowed is False
        assert comment.path == "src/shop/cart.py"
        assert comment.line == 1
        assert comment.verdict == CommentVerdict.SIMPLE
        assert comment.reason == "asks a rename"
        assert comment.outcome == CommentOutcome.ANSWERED
        assert comment.fix_sha == "0c7d2e9"

    def test_an_integer_id_becomes_its_text(self) -> None:
        assert WatchedComment.model_validate({**VALID, "id": 1744120}).id == "1744120"

    def test_a_path_without_a_line_is_accepted(self) -> None:
        comment = WatchedComment.model_validate({**VALID, "path": "src/shop/cart.py"})
        assert comment.line is None

    @pytest.mark.parametrize(
        ("field", "default"),
        [
            ("path", None),
            ("line", None),
            ("verdict", None),
            ("reason", ""),
            ("outcome", CommentOutcome.PENDING),
            ("fix-sha", None),
        ],
    )
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        comment = WatchedComment.model_validate({**VALID, field: None})
        assert getattr(comment, field.replace("-", "_")) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SEWatchedCommentInvalidId),
            ("id", "  ", SEWatchedCommentInvalidId),
            ("id", True, SEWatchedCommentInvalidId),
            ("id", None, SEWatchedCommentInvalidId),
            ("author", "", SEWatchedCommentInvalidAuthor),
            ("author", "  ", SEWatchedCommentInvalidAuthor),
            ("author", 3, SEWatchedCommentInvalidAuthor),
            ("author", None, SEWatchedCommentInvalidAuthor),
            ("allowed", "yes", SEWatchedCommentInvalidAllowed),
            ("allowed", 1, SEWatchedCommentInvalidAllowed),
            ("allowed", None, SEWatchedCommentInvalidAllowed),
            ("path", "", SEWatchedCommentInvalidPath),
            ("path", "  ", SEWatchedCommentInvalidPath),
            ("path", 3, SEWatchedCommentInvalidPath),
            ("line", 0, SEWatchedCommentInvalidLine),
            ("line", -1, SEWatchedCommentInvalidLine),
            ("line", True, SEWatchedCommentInvalidLine),
            ("line", 1.5, SEWatchedCommentInvalidLine),
            ("body-sha", "", SEWatchedCommentInvalidBodySha),
            ("body-sha", "b" * 63, SEWatchedCommentInvalidBodySha),
            ("body-sha", "b" * 65, SEWatchedCommentInvalidBodySha),
            ("body-sha", "B" * 64, SEWatchedCommentInvalidBodySha),
            ("body-sha", "g" * 64, SEWatchedCommentInvalidBodySha),
            ("body-sha", 3, SEWatchedCommentInvalidBodySha),
            ("body-sha", None, SEWatchedCommentInvalidBodySha),
            ("verdict", "maybe", SEWatchedCommentInvalidVerdict),
            ("verdict", "", SEWatchedCommentInvalidVerdict),
            ("verdict", True, SEWatchedCommentInvalidVerdict),
            ("reason", 3, SEWatchedCommentInvalidReason),
            ("reason", True, SEWatchedCommentInvalidReason),
            ("outcome", "done", SEWatchedCommentInvalidOutcome),
            ("outcome", "", SEWatchedCommentInvalidOutcome),
            ("outcome", 3, SEWatchedCommentInvalidOutcome),
            ("fix-sha", "", SEWatchedCommentInvalidFixSha),
            ("fix-sha", "a" * 6, SEWatchedCommentInvalidFixSha),
            ("fix-sha", "a" * 41, SEWatchedCommentInvalidFixSha),
            ("fix-sha", "zzzzzzz", SEWatchedCommentInvalidFixSha),
            ("fix-sha", 3, SEWatchedCommentInvalidFixSha),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            WatchedComment.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidWatchedCommentException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            WatchedComment.model_validate({**VALID, "body": "Please rename this."})

    def test_round_trip(self) -> None:
        comment = WatchedComment.model_validate(
            {**VALID, "path": "a.py", "line": 12, "verdict": "simple", "outcome": "pushed", "fix-sha": "0c7d2e9"}
        )
        dumped = comment.model_dump(mode="json", by_alias=True)
        assert dumped["body-sha"] == BODY_SHA
        assert dumped["fix-sha"] == "0c7d2e9"
        assert dumped["outcome"] == "pushed"
        assert WatchedComment.model_validate(dumped) == comment
        assert WatchedComment.model_validate_json(comment.model_dump_json(by_alias=True)) == comment

    def test_a_line_without_a_path_is_refused(self) -> None:
        with pytest.raises(SEWatchedCommentLineWithoutPath) as raised:
            WatchedComment.model_validate({**VALID, "line": 12})
        assert isinstance(raised.value, SEInvalidWatchedCommentException)

    @pytest.mark.parametrize("outcome", [item for item in CommentOutcome if item is not CommentOutcome.PENDING])
    def test_a_missing_verdict_is_refused_unless_the_outcome_is_pending(self, outcome: CommentOutcome) -> None:
        with pytest.raises(SEWatchedCommentVerdictMissing) as raised:
            WatchedComment.model_validate({**VALID, "outcome": outcome.value})
        assert isinstance(raised.value, SEInvalidWatchedCommentException)

    def test_the_model_is_frozen(self) -> None:
        comment = WatchedComment.model_validate(VALID)
        with pytest.raises(ValidationError):
            comment.author = "bob"  # type: ignore[misc]

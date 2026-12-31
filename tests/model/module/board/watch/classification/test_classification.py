from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.watch.classification.classification import CommentClassification
from hscaffold.model.module.board.watch.classification.enums import ClassifierReason, ClassifierVerdict
from hscaffold.model.module.board.watch.classification.exception import (
    SECommentClassificationInvalidReason,
    SECommentClassificationInvalidVerdict,
    SECommentClassificationReasonMismatch,
    SEInvalidCommentClassificationException,
)

VALID: Dict[str, JsonValue] = {"verdict": "simple", "reason": "one-change"}


class TestCommentClassification:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError) as raised:
            CommentClassification.model_validate({})
        assert {error["loc"] for error in raised.value.errors()} == {("verdict",), ("reason",)}

    def test_full_valid_construction(self) -> None:
        answer = CommentClassification.model_validate({"verdict": " not-simple ", "reason": " question\n"})
        assert answer.verdict is ClassifierVerdict.NOT_SIMPLE
        assert answer.reason is ClassifierReason.QUESTION

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("verdict", SECommentClassificationInvalidVerdict),
            ("reason", SECommentClassificationInvalidReason),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            CommentClassification.model_validate({**VALID, field: None})

    @pytest.mark.parametrize("value", ["", "  ", "maybe", "SIMPLE", "not_simple", 5, True, [], {}])
    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("verdict", SECommentClassificationInvalidVerdict),
            ("reason", SECommentClassificationInvalidReason),
        ],
    )
    def test_rejects_bad_values(self, field: str, exception: Type[SEInvalidModelException], value: JsonValue) -> None:
        with pytest.raises(exception):
            CommentClassification.model_validate({**VALID, field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="extra"):
            CommentClassification.model_validate({**VALID, "comment": "Rename it."})

    def test_round_trip(self) -> None:
        answer = CommentClassification.model_validate(VALID)
        assert CommentClassification.model_validate(answer.model_dump()) == answer
        assert CommentClassification.model_validate_json(answer.model_dump_json()) == answer

    @pytest.mark.parametrize("reason", ["choice", "disagreement", "no-change", "question", "several-changes"])
    def test_a_simple_verdict_with_any_reason_but_one_change_is_refused(self, reason: str) -> None:
        with pytest.raises(SECommentClassificationReasonMismatch):
            CommentClassification.model_validate({"verdict": "simple", "reason": reason})

    def test_a_not_simple_verdict_with_one_change_is_refused(self) -> None:
        with pytest.raises(SECommentClassificationReasonMismatch):
            CommentClassification.model_validate({"verdict": "not-simple", "reason": "one-change"})

    @pytest.mark.parametrize("reason", ["choice", "disagreement", "no-change", "question", "several-changes"])
    def test_a_not_simple_verdict_takes_every_other_reason(self, reason: str) -> None:
        answer = CommentClassification.model_validate({"verdict": "not-simple", "reason": reason})
        assert answer.reason.value == reason

    @pytest.mark.parametrize(
        "exception",
        [
            SECommentClassificationInvalidReason,
            SECommentClassificationInvalidVerdict,
            SECommentClassificationReasonMismatch,
        ],
    )
    def test_every_exception_is_a_classification_exception(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidCommentClassificationException)
        assert issubclass(SEInvalidCommentClassificationException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        answer = CommentClassification.model_validate(VALID)
        with pytest.raises(ValidationError):
            answer.verdict = ClassifierVerdict.NOT_SIMPLE

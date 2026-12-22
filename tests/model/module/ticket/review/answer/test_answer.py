from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.review.answer.answer import ReviewAnswer
from hscaffold.model.module.ticket.review.answer.exception import (
    SEInvalidReviewAnswerException,
    SEReviewAnswerInvalidFindings,
    SEReviewAnswerInvalidVerdict,
    SEReviewAnswerVerdictMismatch,
)
from hscaffold.model.module.ticket.review.enums import ReviewDecision
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding

BLOCKING: Dict[str, JsonValue] = {"severity": "blocking", "text": "Fix this."}
FOLLOW_UP: Dict[str, JsonValue] = {"severity": "follow-up", "text": "Later."}


def valid_data() -> Dict[str, JsonValue]:
    return {"verdict": "approve"}


class TestReviewAnswer:
    def test_defaults(self) -> None:
        answer = ReviewAnswer.model_validate(valid_data())

        assert answer.findings == []
        assert answer.blocking == []
        assert answer.follow_ups == []
        assert ReviewAnswer.model_fields["verdict"].is_required()

    def test_full_valid_construction(self) -> None:
        blocking = ReviewFinding.model_validate(BLOCKING)
        follow_up = ReviewFinding.model_validate(FOLLOW_UP)

        answer = ReviewAnswer(verdict=ReviewDecision.CHANGES, findings=[blocking, follow_up])

        assert answer.verdict is ReviewDecision.CHANGES
        assert answer.findings == [blocking, follow_up]
        assert answer.blocking == [blocking]
        assert answer.follow_ups == [follow_up]

    def test_none_becomes_the_default(self) -> None:
        answer = ReviewAnswer.model_validate({**valid_data(), "findings": None})

        assert answer.findings == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("verdict", "maybe", SEReviewAnswerInvalidVerdict),
            ("verdict", "", SEReviewAnswerInvalidVerdict),
            ("verdict", 5, SEReviewAnswerInvalidVerdict),
            ("verdict", None, SEReviewAnswerInvalidVerdict),
            ("findings", "one", SEReviewAnswerInvalidFindings),
            ("findings", [5], SEReviewAnswerInvalidFindings),
            ("findings", [{"severity": "blocking"}], SEReviewAnswerInvalidFindings),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            ReviewAnswer.model_validate(data)

    def test_an_approve_answer_holding_a_blocking_finding_is_refused(self) -> None:
        with pytest.raises(SEReviewAnswerVerdictMismatch):
            ReviewAnswer.model_validate({"verdict": "approve", "findings": [BLOCKING]})

    def test_a_changes_answer_with_no_blocking_finding_is_refused(self) -> None:
        with pytest.raises(SEReviewAnswerVerdictMismatch):
            ReviewAnswer.model_validate({"verdict": "changes", "findings": [FOLLOW_UP]})

    def test_a_changes_answer_with_no_finding_is_refused(self) -> None:
        with pytest.raises(SEReviewAnswerVerdictMismatch):
            ReviewAnswer.model_validate({"verdict": "changes"})

    def test_an_approve_answer_may_hold_follow_ups(self) -> None:
        answer = ReviewAnswer.model_validate({"verdict": "approve", "findings": [FOLLOW_UP]})

        assert answer.blocking == []
        assert len(answer.follow_ups) == 1

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ReviewAnswer.model_validate({**valid_data(), "colour": "red"})

    def test_round_trip(self) -> None:
        answer = ReviewAnswer.model_validate({"verdict": "changes", "findings": [BLOCKING, FOLLOW_UP]})

        assert ReviewAnswer.model_validate(answer.model_dump()) == answer
        assert ReviewAnswer.model_validate_json(answer.model_dump_json()) == answer

    def test_the_model_is_frozen(self) -> None:
        answer = ReviewAnswer.model_validate(valid_data())

        with pytest.raises(ValidationError):
            answer.verdict = ReviewDecision.CHANGES

    @pytest.mark.parametrize(
        "exception",
        [SEReviewAnswerInvalidFindings, SEReviewAnswerInvalidVerdict, SEReviewAnswerVerdictMismatch],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidReviewAnswerException)
        assert issubclass(SEInvalidReviewAnswerException, SEInvalidModelException)

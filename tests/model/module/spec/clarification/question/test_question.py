from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime, timedelta
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.clarification.enums import ClarificationAnswer, ClarificationCheck, ClarificationMode
from hscaffold.model.module.spec.clarification.finding.exception import (
    SEClarificationFindingInvalidOptions,
    SEClarificationFindingInvalidRecommended,
)
from hscaffold.model.module.spec.clarification.question.exception import (
    SEClarificationQuestionAnswerIncomplete,
    SEClarificationQuestionInvalidAnswer,
    SEClarificationQuestionInvalidAnsweredAt,
    SEClarificationQuestionInvalidApplied,
    SEClarificationQuestionInvalidId,
    SEClarificationQuestionInvalidMode,
    SEClarificationQuestionInvalidTextDigest,
    SEInvalidClarificationQuestionException,
)
from hscaffold.model.module.spec.clarification.question.question import ClarificationQuestion

DIGEST = "sha256:" + "a" * 64
EDIT: Dict[str, JsonValue] = {"page": "a/b.md", "line": 3, "before": "quickly", "after": "within 5 seconds"}
NOON = datetime(2026, 12, 11, 10, 4, tzinfo=UTC)


def a_question(**changes: JsonValue) -> ClarificationQuestion:
    data: Dict[str, JsonValue] = {
        "id": "Q-001",
        "check": "wording",
        "page": "a/b.md",
        "line": 3,
        "finding": "A vague word.",
        "options": [
            {"label": "Within 5 seconds", "edit": EDIT},
            {"label": "Within 10 seconds"},
            {"label": "Own", "free": True},
        ],
        "mode": "asked",
        "text-digest": DIGEST,
    }
    data.update(changes)
    return ClarificationQuestion.model_validate(data)


class TestClarificationQuestion:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            ClarificationQuestion.model_validate({})
        question = a_question()
        assert (question.answer, question.answered_at, question.applied, question.recommended) == (None, None, False, 1)

    @pytest.mark.parametrize("field", ["id", "check", "page", "line", "finding", "options", "mode", "text-digest"])
    def test_no_required_field_has_a_default(self, field: str) -> None:
        data: Dict[str, JsonValue] = {
            "id": "Q-001",
            "check": "wording",
            "page": "a/b.md",
            "line": 3,
            "finding": "A vague word.",
            "options": [{"label": "One"}, {"label": "Two"}],
            "mode": "asked",
            "text-digest": DIGEST,
        }
        del data[field]
        with pytest.raises(ValidationError):
            ClarificationQuestion.model_validate(data)

    def test_full_valid_construction(self) -> None:
        question = a_question(answer=1, **{"answered-at": "2026-12-11T10:04:00Z"}, applied=True)
        assert question.id == "Q-001"
        assert question.check is ClarificationCheck.WORDING
        assert question.mode is ClarificationMode.ASKED
        assert question.text_digest == DIGEST
        assert question.answer == 1
        assert question.answered_at == NOON
        assert question.applied is True

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("id", SEClarificationQuestionInvalidId),
            ("mode", SEClarificationQuestionInvalidMode),
            ("text-digest", SEClarificationQuestionInvalidTextDigest),
        ],
    )
    def test_none_is_refused_for_a_required_field(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_question(**{field: None})

    def test_none_becomes_the_default(self) -> None:
        question = a_question(answer=None, applied=None, recommended=None, **{"answered-at": None})
        assert (question.answer, question.answered_at, question.applied, question.recommended) == (None, None, False, 1)

    @pytest.mark.parametrize(
        ("changes", "exception"),
        [
            ({"id": "Q-1"}, SEClarificationQuestionInvalidId),
            ({"id": "Q-12"}, SEClarificationQuestionInvalidId),
            ({"id": "q-001"}, SEClarificationQuestionInvalidId),
            ({"id": "Q-001x"}, SEClarificationQuestionInvalidId),
            ({"id": "xQ-001"}, SEClarificationQuestionInvalidId),
            ({"id": ""}, SEClarificationQuestionInvalidId),
            ({"id": 1}, SEClarificationQuestionInvalidId),
            ({"mode": "loud"}, SEClarificationQuestionInvalidMode),
            ({"mode": ""}, SEClarificationQuestionInvalidMode),
            ({"mode": 3}, SEClarificationQuestionInvalidMode),
            ({"text-digest": "sha256:abc"}, SEClarificationQuestionInvalidTextDigest),
            ({"text-digest": "a" * 64}, SEClarificationQuestionInvalidTextDigest),
            ({"text-digest": "sha256:" + "A" * 64}, SEClarificationQuestionInvalidTextDigest),
            ({"text-digest": DIGEST + "0"}, SEClarificationQuestionInvalidTextDigest),
            ({"text-digest": 5}, SEClarificationQuestionInvalidTextDigest),
            ({"answer": 4, "answered-at": "2026-12-11T10:04:00Z"}, SEClarificationQuestionInvalidAnswer),
            ({"answer": 0, "answered-at": "2026-12-11T10:04:00Z"}, SEClarificationQuestionInvalidAnswer),
            ({"answer": -1, "answered-at": "2026-12-11T10:04:00Z"}, SEClarificationQuestionInvalidAnswer),
            ({"answer": True, "answered-at": "2026-12-11T10:04:00Z"}, SEClarificationQuestionInvalidAnswer),
            ({"answer": "maybe", "answered-at": "2026-12-11T10:04:00Z"}, SEClarificationQuestionInvalidAnswer),
            ({"answer": 1, "answered-at": "not a time"}, SEClarificationQuestionInvalidAnsweredAt),
            ({"answer": 1, "answered-at": "2026-12-11T10:04:00"}, SEClarificationQuestionInvalidAnsweredAt),
            ({"answer": 1, "answered-at": 5}, SEClarificationQuestionInvalidAnsweredAt),
            ({"answer": 1, "answered-at": datetime(2026, 12, 11, 10, 4)}, SEClarificationQuestionInvalidAnsweredAt),
            ({"applied": "yes"}, SEClarificationQuestionInvalidApplied),
            ({"applied": 1}, SEClarificationQuestionInvalidApplied),
            ({"applied": True}, SEClarificationQuestionInvalidApplied),
            (
                {"answer": "keep", "answered-at": "2026-12-11T10:04:00Z", "applied": True},
                SEClarificationQuestionInvalidApplied,
            ),
            (
                {"answer": "skip", "answered-at": "2026-12-11T10:04:00Z", "applied": True},
                SEClarificationQuestionInvalidApplied,
            ),
            ({"answer": 1}, SEClarificationQuestionAnswerIncomplete),
            ({"answer": "keep"}, SEClarificationQuestionAnswerIncomplete),
            ({"answered-at": "2026-12-11T10:04:00Z"}, SEClarificationQuestionAnswerIncomplete),
        ],
    )
    def test_rejects_bad_values(self, changes: Dict[str, JsonValue], exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_question(**changes)

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("options", [{"label": "Only one"}], SEClarificationFindingInvalidOptions),
            ("recommended", 2, SEClarificationFindingInvalidRecommended),
        ],
    )
    def test_the_inherited_rules_raise_the_exceptions_of_the_finding(
        self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]
    ) -> None:
        with pytest.raises(exception):
            a_question(**{field: bad})

    def test_an_answer_outside_the_options_is_refused(self) -> None:
        with pytest.raises(SEClarificationQuestionInvalidAnswer):
            a_question(answer=4, **{"answered-at": "2026-12-11T10:04:00Z"})

    @pytest.mark.parametrize("answer", [1, 2, 3, "keep", "skip", ClarificationAnswer.KEEP, ClarificationAnswer.SKIP])
    def test_an_answer_is_accepted(self, answer: JsonValue) -> None:
        assert a_question(answer=answer, **{"answered-at": "2026-12-11T10:04:00Z"}).answer == answer

    def test_an_answer_without_its_time_is_refused(self) -> None:
        with pytest.raises(SEClarificationQuestionAnswerIncomplete):
            a_question(answer=1)

    def test_a_time_without_its_answer_is_refused(self) -> None:
        with pytest.raises(SEClarificationQuestionAnswerIncomplete):
            a_question(**{"answered-at": "2026-12-11T10:04:00Z"})

    def test_applied_without_a_number_as_answer_is_refused(self) -> None:
        with pytest.raises(SEClarificationQuestionInvalidApplied):
            a_question(applied=True)

    def test_a_time_is_stored_in_utc(self) -> None:
        question = a_question(answer=1, **{"answered-at": "2026-12-11T12:04:00+02:00"})
        assert question.answered_at == NOON
        assert question.answered_at is not None
        assert question.answered_at.utcoffset() == timedelta(0)

    def test_the_patterns_are_pinned(self) -> None:
        assert ClarificationQuestion.ID_PATTERN == r"Q-\d{3,}"
        assert ClarificationQuestion.DIGEST_PATTERN == r"sha256:[0-9a-f]{64}"

    def test_an_id_may_have_more_than_three_digits(self) -> None:
        assert a_question(id="Q-1234").id == "Q-1234"

    def test_the_json_keys_are_kebab_case(self) -> None:
        question = a_question(answer=1, **{"answered-at": "2026-12-11T10:04:00Z"})
        dumped = question.model_dump(by_alias=True)
        assert "answered-at" in dumped
        assert "text-digest" in dumped
        assert "answered_at" not in dumped
        assert "text_digest" not in dumped

    @pytest.mark.parametrize(
        ("changes", "closed"),
        [
            ({}, False),
            ({"answer": "skip", "answered-at": "2026-12-11T10:04:00Z"}, False),
            ({"answer": "keep", "answered-at": "2026-12-11T10:04:00Z"}, True),
            ({"answer": 1, "answered-at": "2026-12-11T10:04:00Z", "applied": True}, True),
            ({"answer": 1, "answered-at": "2026-12-11T10:04:00Z", "applied": False}, False),
            ({"answer": 2, "answered-at": "2026-12-11T10:04:00Z"}, True),
            ({"answer": 3, "answered-at": "2026-12-11T10:04:00Z"}, False),
        ],
        ids=["no-answer", "skip", "keep", "edit-applied", "edit-declined", "option-without-edit", "free-not-applied"],
    )
    def test_is_closed(self, changes: Dict[str, JsonValue], closed: bool) -> None:
        assert a_question(**changes).is_closed is closed

    def test_the_key_is_what_makes_two_questions_the_same_finding(self) -> None:
        assert a_question().key == ("wording", "a/b.md", "A vague word.", DIGEST)

    def test_the_key_ignores_the_line_number(self) -> None:
        assert a_question(line=9).key == a_question(line=3).key

    def test_answered_gives_a_new_validated_question(self) -> None:
        first = a_question()
        second = first.answered(1, NOON, applied=True)
        assert (second.answer, second.answered_at, second.applied) == (1, NOON, True)
        assert (first.answer, first.answered_at, first.applied) == (None, None, False)
        assert second.id == first.id

    def test_answered_refuses_an_answer_outside_the_options(self) -> None:
        with pytest.raises(SEClarificationQuestionInvalidAnswer):
            a_question().answered(9, NOON)

    def test_answered_refuses_applied_without_a_number(self) -> None:
        with pytest.raises(SEClarificationQuestionInvalidApplied):
            a_question().answered(ClarificationAnswer.KEEP, NOON, applied=True)

    def test_warned_gives_a_new_question_in_warning_mode(self) -> None:
        first = a_question()
        second = first.warned()
        assert second.mode is ClarificationMode.WARNING
        assert first.mode is ClarificationMode.ASKED
        assert second.key == first.key

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_question(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_question().applied = True

    @pytest.mark.parametrize(
        "exception",
        [
            SEClarificationQuestionAnswerIncomplete,
            SEClarificationQuestionInvalidAnswer,
            SEClarificationQuestionInvalidAnsweredAt,
            SEClarificationQuestionInvalidApplied,
            SEClarificationQuestionInvalidId,
            SEClarificationQuestionInvalidMode,
            SEClarificationQuestionInvalidTextDigest,
        ],
    )
    def test_each_question_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidClarificationQuestionException)
        assert issubclass(SEInvalidClarificationQuestionException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        question = a_question(answer=1, **{"answered-at": "2026-12-11T10:04:00Z"}, applied=True)
        assert ClarificationQuestion.model_validate(question.model_dump(by_alias=True)) == question
        assert ClarificationQuestion.model_validate_json(question.model_dump_json(by_alias=True)) == question

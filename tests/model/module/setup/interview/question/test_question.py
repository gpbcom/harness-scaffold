from __future__ import annotations

from typing import Dict, List, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.model.module.setup.interview.question.exception import (
    SEInterviewQuestionDuplicateOption,
    SEInterviewQuestionInvalidHarnessKey,
    SEInterviewQuestionInvalidId,
    SEInterviewQuestionInvalidOptions,
    SEInterviewQuestionInvalidPart,
    SEInterviewQuestionInvalidPosition,
    SEInterviewQuestionInvalidText,
    SEInterviewQuestionInvalidTopicId,
    SEInterviewQuestionInvalidTopicTitle,
    SEInterviewQuestionInvalidTotal,
    SEInterviewQuestionOptionCount,
    SEInterviewQuestionOptionOrder,
    SEInvalidInterviewQuestionException,
)
from hscaffold.model.module.setup.interview.question.option.option import QuestionOption
from hscaffold.model.module.setup.interview.question.question import InterviewQuestion
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart

Option = Dict[str, Union[str, bool]]
Values = Dict[str, Union[str, int, bool, List[Option], None]]


def an_option(option_id: str, **extra: Union[str, bool]) -> Option:
    option: Option = {"id": option_id, "label": option_id.upper()}
    option.update(extra)
    return option


class TestInterviewQuestion:
    @pytest.fixture
    def values(self) -> Values:
        return {
            "id": "TT-02.1",
            "topic_id": "TT-02",
            "topic_title": "Tests",
            "part": "technical",
            "position": 2,
            "total": 5,
            "text": "Which test runner?",
        }

    def test_defaults(self, values: Values) -> None:
        question = InterviewQuestion.model_validate(values)
        assert question.options == []
        assert question.harness_key is None
        assert question.recommended is None
        assert question.proposal is None
        assert InterviewQuestion.OPTIONS_MIN == 2
        assert InterviewQuestion.OPTIONS_MAX == 4

    def test_full_valid_construction(self, values: Values) -> None:
        values["options"] = [an_option("a", recommended=True), an_option("b")]
        values["harness_key"] = "test-runner"
        question = InterviewQuestion.model_validate(values)
        assert question.id == "TT-02.1"
        assert question.topic_id == "TT-02"
        assert question.topic_title == "Tests"
        assert question.part is InterviewPart.TECHNICAL
        assert (question.position, question.total) == (2, 5)
        assert question.text == "Which test runner?"
        assert [option.id for option in question.options] == ["a", "b"]
        assert question.harness_key == "test-runner"
        assert isinstance(question.options[0], QuestionOption)

    @pytest.mark.parametrize("field", ["options", "harness_key"])
    def test_none_becomes_the_default(self, values: Values, field: str) -> None:
        defaults = InterviewQuestion.model_validate(values)
        values[field] = None
        assert getattr(InterviewQuestion.model_validate(values), field) == getattr(defaults, field)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SEInterviewQuestionInvalidId),
            ("id", None, SEInterviewQuestionInvalidId),
            ("topic_id", "", SEInterviewQuestionInvalidTopicId),
            ("topic_id", 3, SEInterviewQuestionInvalidTopicId),
            ("topic_title", "  ", SEInterviewQuestionInvalidTopicTitle),
            ("topic_title", None, SEInterviewQuestionInvalidTopicTitle),
            ("part", "other", SEInterviewQuestionInvalidPart),
            ("part", None, SEInterviewQuestionInvalidPart),
            ("position", 0, SEInterviewQuestionInvalidPosition),
            ("position", True, SEInterviewQuestionInvalidPosition),
            ("position", "2", SEInterviewQuestionInvalidPosition),
            ("total", 0, SEInterviewQuestionInvalidTotal),
            ("total", True, SEInterviewQuestionInvalidTotal),
            ("total", "5", SEInterviewQuestionInvalidTotal),
            ("text", "", SEInterviewQuestionInvalidText),
            ("text", "   ", SEInterviewQuestionInvalidText),
            ("text", None, SEInterviewQuestionInvalidText),
            ("options", "a", SEInterviewQuestionInvalidOptions),
            ("harness_key", "a b", SEInterviewQuestionInvalidHarnessKey),
            ("harness_key", "", SEInterviewQuestionInvalidHarnessKey),
            ("harness_key", 3, SEInterviewQuestionInvalidHarnessKey),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Values,
        field: str,
        value: Union[str, int, bool, None],
        exception: Type[SEInvalidInterviewQuestionException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            InterviewQuestion.model_validate(values)

    @pytest.mark.parametrize("count", [0, 2, 3, 4])
    def test_a_question_has_no_options_or_two_to_four(self, values: Values, count: int) -> None:
        values["options"] = [an_option(f"o{index}") for index in range(count)]
        assert len(InterviewQuestion.model_validate(values).options) == count

    @pytest.mark.parametrize("count", [1, 5, 6])
    def test_one_option_or_more_than_four_are_refused(self, values: Values, count: int) -> None:
        values["options"] = [an_option(f"o{index}") for index in range(count)]
        with pytest.raises(SEInterviewQuestionOptionCount):
            InterviewQuestion.model_validate(values)

    def test_the_recommended_option_must_come_first(self, values: Values) -> None:
        values["options"] = [an_option("a"), an_option("b", recommended=True)]
        with pytest.raises(SEInterviewQuestionOptionOrder):
            InterviewQuestion.model_validate(values)

    def test_the_recommended_option_first_is_accepted_and_exposed(self, values: Values) -> None:
        values["options"] = [an_option("a", recommended=True), an_option("b")]
        question = InterviewQuestion.model_validate(values)
        assert question.recommended is not None
        assert question.recommended.id == "a"
        assert question.proposal is None

    def test_a_proposed_option_must_come_first(self, values: Values) -> None:
        values["options"] = [an_option("a"), an_option("b", **{"proposed-from": "pyproject.toml"})]
        with pytest.raises(SEInterviewQuestionOptionOrder):
            InterviewQuestion.model_validate(values)

    def test_the_proposed_option_comes_before_the_recommended_one(self, values: Values) -> None:
        values["options"] = [
            an_option("a", **{"proposed-from": "pyproject.toml"}),
            an_option("b", recommended=True),
        ]
        question = InterviewQuestion.model_validate(values)
        assert question.proposal is not None
        assert question.proposal.id == "a"
        assert question.recommended is not None
        assert question.recommended.id == "b"

    def test_a_recommended_option_before_the_proposed_one_is_refused(self, values: Values) -> None:
        values["options"] = [
            an_option("a", recommended=True),
            an_option("b", **{"proposed-from": "pyproject.toml"}),
        ]
        with pytest.raises(SEInterviewQuestionOptionOrder):
            InterviewQuestion.model_validate(values)

    def test_at_most_one_option_is_recommended(self, values: Values) -> None:
        values["options"] = [an_option("a", recommended=True), an_option("b", recommended=True)]
        with pytest.raises(SEInterviewQuestionOptionOrder):
            InterviewQuestion.model_validate(values)

    def test_at_most_one_option_is_proposed(self, values: Values) -> None:
        values["options"] = [
            an_option("a", **{"proposed-from": "x"}),
            an_option("b", **{"proposed-from": "y"}),
        ]
        with pytest.raises(SEInterviewQuestionOptionOrder):
            InterviewQuestion.model_validate(values)

    def test_duplicate_option_ids_are_refused(self, values: Values) -> None:
        values["options"] = [an_option("a"), an_option("a")]
        with pytest.raises(SEInterviewQuestionDuplicateOption):
            InterviewQuestion.model_validate(values)

    def test_an_option_id_free_is_refused(self, values: Values) -> None:
        values["options"] = [an_option("free"), an_option("b")]
        with pytest.raises(SEInvalidInterviewQuestionException):
            InterviewQuestion.model_validate(values)

    def test_the_position_cannot_exceed_the_total(self, values: Values) -> None:
        values.update({"position": 6, "total": 5})
        with pytest.raises(SEInterviewQuestionInvalidPosition):
            InterviewQuestion.model_validate(values)

    def test_the_last_position_equals_the_total(self, values: Values) -> None:
        values.update({"position": 5, "total": 5})
        assert InterviewQuestion.model_validate(values).position == 5

    @pytest.mark.parametrize("question_id", ["TT-03.1", "TT-02", "TT-02x1", "TT-0.1"])
    def test_the_question_id_must_start_with_its_topic_id_and_a_dot(self, values: Values, question_id: str) -> None:
        values["id"] = question_id
        with pytest.raises(SEInterviewQuestionInvalidId):
            InterviewQuestion.model_validate(values)

    def test_every_field_exception_is_an_interview_question_exception(self) -> None:
        for exception in (
            SEInterviewQuestionDuplicateOption,
            SEInterviewQuestionInvalidId,
            SEInterviewQuestionInvalidPosition,
            SEInterviewQuestionOptionCount,
            SEInterviewQuestionOptionOrder,
        ):
            assert issubclass(exception, SEInvalidInterviewQuestionException)

    def test_a_question_is_frozen(self, values: Values) -> None:
        question = InterviewQuestion.model_validate(values)
        with pytest.raises(ValidationError):
            question.text = "other"

    def test_rejects_unknown_keys(self, values: Values) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            InterviewQuestion.model_validate(values)

    def test_round_trip(self, values: Values) -> None:
        values["options"] = [an_option("a", recommended=True), an_option("b")]
        values["harness_key"] = "test-runner"
        question = InterviewQuestion.model_validate(values)
        dumped = question.model_dump(mode="json")
        assert "topic-id" in dumped
        assert InterviewQuestion.model_validate(dumped) == question

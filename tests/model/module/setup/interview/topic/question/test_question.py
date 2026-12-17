from __future__ import annotations

# Standard library imports
from typing import Dict, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.setup.interview.topic.option.option import TopicOption
from hscaffold.model.module.setup.interview.topic.question.exception import (
    SEInvalidTopicQuestionException,
    SETopicQuestionInvalidAddedBy,
    SETopicQuestionInvalidCondition,
    SETopicQuestionInvalidId,
    SETopicQuestionInvalidOptions,
    SETopicQuestionInvalidOwnAnswer,
    SETopicQuestionInvalidText,
)
from hscaffold.model.module.setup.interview.topic.question.question import TopicQuestion


def _options() -> JsonValue:
    return [{"label": "Yes", "recommended": True}, {"label": "No"}]


def _data(changes: Optional[Dict[str, JsonValue]] = None) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {"id": "TT-29.1", "text": "Use it?", "options": _options()}
    data.update(changes or {})
    return data


class TestTopicQuestion:
    def test_defaults(self) -> None:
        question = TopicQuestion.model_validate(_data())

        assert question.own_answer is True
        assert question.condition is None
        assert question.added_by is None

    def test_full_valid_construction(self) -> None:
        question = TopicQuestion.model_validate(
            _data(
                {
                    "text": " Use it? ",
                    "own-answer": False,
                    "condition": "gui and answer:FT-06",
                    "added-by": "python",
                }
            )
        )

        assert question.text == "Use it?"
        assert question.own_answer is False
        assert question.condition == "gui and answer:FT-06"
        assert question.added_by == "python"
        assert question.options[0] == TopicOption(label="Yes", recommended=True)

    def test_none_becomes_the_default(self) -> None:
        question = TopicQuestion.model_validate(_data({"own-answer": None, "condition": None, "added-by": None}))

        assert question.own_answer is True
        assert question.condition is None
        assert question.added_by is None

    @pytest.mark.parametrize(
        ("changes", "error"),
        [
            ({"id": "TT-1.1"}, SETopicQuestionInvalidId),
            ({"id": "TT-01"}, SETopicQuestionInvalidId),
            ({"id": "XX-01.1"}, SETopicQuestionInvalidId),
            ({"id": 5}, SETopicQuestionInvalidId),
            ({"text": ""}, SETopicQuestionInvalidText),
            ({"text": 5}, SETopicQuestionInvalidText),
            ({"options": []}, SETopicQuestionInvalidOptions),
            ({"options": "Yes"}, SETopicQuestionInvalidOptions),
            ({"options": [{"label": "No"}, {"label": "Yes", "recommended": True}]}, SETopicQuestionInvalidOptions),
            (
                {"options": [{"label": "A", "recommended": True}, {"label": "B", "recommended": True}]},
                SETopicQuestionInvalidOptions,
            ),
            ({"own-answer": "yes"}, SETopicQuestionInvalidOwnAnswer),
            ({"condition": "sometimes"}, SETopicQuestionInvalidCondition),
            ({"condition": ""}, SETopicQuestionInvalidCondition),
            ({"added-by": "Python"}, SETopicQuestionInvalidAddedBy),
        ],
    )
    def test_rejects_bad_values(
        self, changes: Dict[str, JsonValue], error: Type[SEInvalidTopicQuestionException]
    ) -> None:
        with pytest.raises(error):
            TopicQuestion.model_validate(_data(changes))

    def test_a_recommended_option_that_is_not_first_is_refused(self) -> None:
        with pytest.raises(SETopicQuestionInvalidOptions):
            TopicQuestion.model_validate(_data({"options": [{"label": "No"}, {"label": "Yes", "recommended": True}]}))

    def test_two_recommended_options_are_refused(self) -> None:
        options: JsonValue = [{"label": "A", "recommended": True}, {"label": "B", "recommended": True}]

        with pytest.raises(SETopicQuestionInvalidOptions):
            TopicQuestion.model_validate(_data({"options": options}))

    def test_options_without_a_recommended_one_are_accepted(self) -> None:
        question = TopicQuestion.model_validate(_data({"options": [{"label": "A"}, {"label": "B"}]}))

        assert question.recommended is None

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            TopicQuestion.model_validate(_data({"colour": "red"}))

    @pytest.mark.parametrize("missing", ["id", "text", "options"])
    def test_a_missing_required_key_is_refused(self, missing: str) -> None:
        data = _data()
        del data[missing]

        with pytest.raises(ValidationError):
            TopicQuestion.model_validate(data)

    def test_the_topic_id_is_the_question_id_without_its_number(self) -> None:
        assert TopicQuestion.model_validate(_data({"id": "TT-29.1"})).topic_id == "TT-29"
        assert TopicQuestion.model_validate(_data({"id": "FT-06.12"})).topic_id == "FT-06"

    def test_recommended_is_the_first_option_when_it_is_recommended(self) -> None:
        question = TopicQuestion.model_validate(_data())

        assert question.recommended is not None
        assert question.recommended.label == "Yes"

    def test_own_answer_and_added_by_are_read_from_their_kebab_case_keys(self) -> None:
        question = TopicQuestion.model_validate(_data({"own-answer": False, "added-by": "python"}))

        assert question.own_answer is False
        assert question.added_by == "python"

    def test_round_trip(self) -> None:
        question = TopicQuestion.model_validate(_data({"own-answer": False, "added-by": "python"}))

        dumped = question.model_dump(by_alias=True)

        assert dumped["own-answer"] is False
        assert dumped["added-by"] == "python"
        assert TopicQuestion.model_validate(dumped) == question

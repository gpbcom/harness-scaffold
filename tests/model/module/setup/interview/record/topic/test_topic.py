from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.answer.answer import InterviewAnswer
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart, TopicState
from hscaffold.model.module.setup.interview.record.topic.exception import (
    SEInterviewTopicDuplicateAnswer,
    SEInterviewTopicForeignAnswer,
    SEInterviewTopicInvalidAnswers,
    SEInterviewTopicInvalidId,
    SEInterviewTopicInvalidPart,
    SEInterviewTopicInvalidReason,
    SEInterviewTopicInvalidState,
    SEInterviewTopicInvalidTitle,
    SEInterviewTopicNoReason,
    SEInvalidInterviewTopicException,
)
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic


def an_answer(answer_id: str = "TT-02.1") -> Dict[str, JsonValue]:
    return {
        "id": answer_id,
        "question": "Which Git host?",
        "answer": "gitlab",
        "state": "answered",
        "given-by": "Ana",
        "on": "2026-12-03",
    }


def a_topic() -> Dict[str, JsonValue]:
    return {"id": "TT-02", "title": "Git host", "part": "technical"}


class TestInterviewTopic:
    def test_defaults(self) -> None:
        topic = InterviewTopic.model_validate(a_topic())

        assert topic.id == "TT-02"
        assert topic.title == "Git host"
        assert topic.part == InterviewPart.TECHNICAL
        assert topic.state == TopicState.PENDING
        assert topic.reason is None
        assert topic.answers == []

    def test_full_valid_construction(self) -> None:
        topic = InterviewTopic.model_validate(
            {
                "id": " TT-02 ",
                "title": " Git host \n",
                "part": " technical ",
                "state": " in-progress ",
                "reason": " waiting for the remote ",
                "answers": [an_answer("TT-02.1"), an_answer("TT-02.2")],
            }
        )

        assert topic.id == "TT-02"
        assert topic.title == "Git host"
        assert topic.part == InterviewPart.TECHNICAL
        assert topic.state == TopicState.IN_PROGRESS
        assert topic.reason == "waiting for the remote"
        assert [answer.id for answer in topic.answers] == ["TT-02.1", "TT-02.2"]
        assert all(isinstance(answer, InterviewAnswer) for answer in topic.answers)

    @pytest.mark.parametrize("field", ["state", "reason", "answers"])
    def test_none_becomes_the_default(self, field: str) -> None:
        data = a_topic()
        data[field] = None

        topic = InterviewTopic.model_validate(data)

        assert topic.state == TopicState.PENDING
        assert topic.reason is None
        assert topic.answers == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SEInterviewTopicInvalidId),
            ("id", "TT 02", SEInterviewTopicInvalidId),
            ("id", "TT-02.1", SEInterviewTopicInvalidId),
            ("id", 5, SEInterviewTopicInvalidId),
            ("id", None, SEInterviewTopicInvalidId),
            ("title", "", SEInterviewTopicInvalidTitle),
            ("title", "   ", SEInterviewTopicInvalidTitle),
            ("title", 5, SEInterviewTopicInvalidTitle),
            ("title", None, SEInterviewTopicInvalidTitle),
            ("part", "unknown", SEInterviewTopicInvalidPart),
            ("part", "", SEInterviewTopicInvalidPart),
            ("part", 5, SEInterviewTopicInvalidPart),
            ("part", None, SEInterviewTopicInvalidPart),
            ("state", "unknown", SEInterviewTopicInvalidState),
            ("state", "", SEInterviewTopicInvalidState),
            ("state", 5, SEInterviewTopicInvalidState),
            ("reason", "", SEInterviewTopicInvalidReason),
            ("reason", "   ", SEInterviewTopicInvalidReason),
            ("reason", True, SEInterviewTopicInvalidReason),
            ("answers", "TT-02.1", SEInterviewTopicInvalidAnswers),
            ("answers", 5, SEInterviewTopicInvalidAnswers),
            ("answers", {"id": "TT-02.1"}, SEInterviewTopicInvalidAnswers),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_topic()
        data[field] = value

        with pytest.raises(exception):
            InterviewTopic.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEInterviewTopicDuplicateAnswer,
            SEInterviewTopicForeignAnswer,
            SEInterviewTopicInvalidAnswers,
            SEInterviewTopicInvalidId,
            SEInterviewTopicInvalidPart,
            SEInterviewTopicInvalidReason,
            SEInterviewTopicInvalidState,
            SEInterviewTopicInvalidTitle,
            SEInterviewTopicNoReason,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidInterviewTopicException)
        assert issubclass(SEInvalidInterviewTopicException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = a_topic()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            InterviewTopic.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        topic = InterviewTopic.model_validate(a_topic())

        with pytest.raises(ValidationError):
            topic.title = "Other"

    def test_round_trip(self) -> None:
        topic = InterviewTopic.model_validate(
            {**a_topic(), "state": "answered", "answers": [an_answer("TT-02.1"), an_answer("TT-02.2")]}
        )

        assert InterviewTopic.model_validate(topic.model_dump()) == topic
        assert InterviewTopic.model_validate_json(topic.model_dump_json()) == topic

    @pytest.mark.parametrize("state", ["open", "not-applicable"])
    def test_an_open_or_not_applicable_topic_with_no_reason_is_refused(self, state: str) -> None:
        with pytest.raises(SEInterviewTopicNoReason):
            InterviewTopic.model_validate({**a_topic(), "state": state})

    @pytest.mark.parametrize("state", ["open", "not-applicable"])
    def test_an_open_or_not_applicable_topic_with_a_reason_is_accepted(self, state: str) -> None:
        topic = InterviewTopic.model_validate({**a_topic(), "state": state, "reason": "no remote yet"})

        assert topic.state == TopicState(state)
        assert topic.reason == "no remote yet"

    @pytest.mark.parametrize("state", ["answered", "in-progress", "pending", "to-review"])
    def test_the_other_states_need_no_reason(self, state: str) -> None:
        assert InterviewTopic.model_validate({**a_topic(), "state": state}).reason is None

    def test_an_answer_of_another_topic_is_refused(self) -> None:
        with pytest.raises(SEInterviewTopicForeignAnswer):
            InterviewTopic.model_validate({**a_topic(), "answers": [an_answer("TT-03.1")]})

    def test_two_answers_with_one_id_are_refused(self) -> None:
        with pytest.raises(SEInterviewTopicDuplicateAnswer):
            InterviewTopic.model_validate({**a_topic(), "answers": [an_answer("TT-02.1"), an_answer("TT-02.1")]})

    def test_answers_with_distinct_ids_are_kept_in_order(self) -> None:
        answers: List[JsonValue] = [an_answer("TT-02.2"), an_answer("TT-02.1")]

        topic = InterviewTopic.model_validate({**a_topic(), "answers": answers})

        assert [answer.id for answer in topic.answers] == ["TT-02.2", "TT-02.1"]

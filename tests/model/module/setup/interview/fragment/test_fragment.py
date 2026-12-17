from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.fragment.exception import (
    SEFragmentDuplicateTopic,
    SEFragmentInvalidTopics,
    SEInvalidFragmentException,
)
from hscaffold.model.module.setup.interview.fragment.fragment import Fragment


def a_topic(topic_id: str = "TT-28") -> Dict[str, JsonValue]:
    return {"topic": topic_id, "options": {f"{topic_id}.1": [{"label": "FastAPI"}]}}


def a_fragment(topics: List[JsonValue]) -> Dict[str, JsonValue]:
    return {"topics": topics}


class TestFragment:
    def test_defaults(self) -> None:
        fragment = Fragment.model_validate(a_fragment([a_topic()]))

        assert len(fragment.topics) == 1
        assert fragment.topics[0].topic == "TT-28"
        assert fragment.topics[0].questions == []

    def test_full_valid_construction(self) -> None:
        fragment = Fragment.model_validate(
            a_fragment(
                [
                    {
                        "topic": " TT-28 ",
                        "options": {"TT-28.1": [{"label": "FastAPI"}]},
                        "questions": [
                            {
                                "id": "TT-28.6",
                                "text": "Which framework?",
                                "options": [{"label": "Litestar", "recommended": True}, {"label": "Flask"}],
                            }
                        ],
                    },
                    a_topic("FT-03"),
                ]
            )
        )

        assert [topic.topic for topic in fragment.topics] == ["TT-28", "FT-03"]
        assert fragment.topics[0].questions[0].id == "TT-28.6"

    def test_none_becomes_the_default(self) -> None:
        topic: Dict[str, JsonValue] = {"topic": "TT-28", "options": {"TT-28.1": [{"label": "A"}]}, "questions": None}

        fragment = Fragment.model_validate(a_fragment([topic]))

        assert fragment.topics[0].questions == []

    @pytest.mark.parametrize(
        "value",
        [[], None, "TT-28", 5, {"topic": "TT-28"}],
    )
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEFragmentInvalidTopics):
            Fragment.model_validate({"topics": value})

    def test_rejects_unknown_keys(self) -> None:
        data = a_fragment([a_topic()])
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            Fragment.model_validate(data)

    def test_a_missing_topics_key_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            Fragment.model_validate({})

    def test_round_trip(self) -> None:
        fragment = Fragment.model_validate(a_fragment([a_topic("TT-28"), a_topic("TT-29")]))

        assert Fragment.model_validate(fragment.model_dump()) == fragment
        assert Fragment.model_validate_json(fragment.model_dump_json(by_alias=True)) == fragment

    def test_a_topic_named_twice_is_refused(self) -> None:
        with pytest.raises(SEFragmentDuplicateTopic) as raised:
            Fragment.model_validate(a_fragment([a_topic("TT-28"), a_topic("TT-29"), a_topic("TT-28")]))

        assert "TT-28" in str(raised.value)

    @pytest.mark.parametrize("exception", [SEFragmentDuplicateTopic, SEFragmentInvalidTopics])
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidFragmentException)
        assert issubclass(SEInvalidFragmentException, SEInvalidModelException)

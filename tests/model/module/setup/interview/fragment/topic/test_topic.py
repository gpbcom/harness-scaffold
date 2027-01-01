from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.fragment.topic.exception import (
    SEFragmentTopicEmpty,
    SEFragmentTopicInvalidOptions,
    SEFragmentTopicInvalidQuestions,
    SEFragmentTopicInvalidTopic,
    SEInvalidFragmentTopicException,
)
from hscaffold.model.module.setup.interview.fragment.topic.question.question import QuestionOptions
from hscaffold.model.module.setup.interview.fragment.topic.topic import FragmentTopic
from hscaffold.model.module.setup.interview.topic.option.option import TopicOption


def a_question(question_id: str = "TT-28.6", recommended: bool = False, **extra: JsonValue) -> Dict[str, JsonValue]:
    question: Dict[str, JsonValue] = {
        "id": question_id,
        "text": "Which framework?",
        "options": [{"label": "Litestar", "recommended": recommended}, {"label": "Flask"}],
    }
    question.update(extra)
    return question


def a_fragment_topic(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {"topic": "TT-28", "options": {"TT-28.1": [{"label": "FastAPI"}]}}
    data.update(changes)
    return data


class TestFragmentTopic:
    def test_defaults(self) -> None:
        fragment_topic = FragmentTopic.model_validate({"topic": "TT-28", "questions": [a_question()]})

        assert fragment_topic.topic == "TT-28"
        assert fragment_topic.options == []
        assert [question.id for question in fragment_topic.questions] == ["TT-28.6"]

    def test_full_valid_construction(self) -> None:
        fragment_topic = FragmentTopic.model_validate(
            {
                "topic": " TT-28 ",
                "options": {"TT-28.1": [{"label": "FastAPI"}, {"label": "Django"}], "TT-28.2": [{"label": "Redis"}]},
                "questions": [a_question("TT-28.6"), a_question("TT-28.7")],
            }
        )

        assert fragment_topic.topic == "TT-28"
        assert [entry.question_id for entry in fragment_topic.options] == ["TT-28.1", "TT-28.2"]
        assert [option.label for option in fragment_topic.options[0].options] == ["FastAPI", "Django"]
        assert [question.id for question in fragment_topic.questions] == ["TT-28.6", "TT-28.7"]

    def test_none_becomes_the_default(self) -> None:
        fragment_topic = FragmentTopic.model_validate({"topic": "TT-28", "options": None, "questions": [a_question()]})
        assert fragment_topic.options == []

        fragment_topic = FragmentTopic.model_validate(
            {"topic": "TT-28", "options": {"TT-28.1": [{"label": "FastAPI"}]}, "questions": None}
        )
        assert fragment_topic.questions == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("topic", "", SEFragmentTopicInvalidTopic),
            ("topic", "   ", SEFragmentTopicInvalidTopic),
            ("topic", "TT-1", SEFragmentTopicInvalidTopic),
            ("topic", "XX-28", SEFragmentTopicInvalidTopic),
            ("topic", "tt-28", SEFragmentTopicInvalidTopic),
            ("topic", "TT-28.1", SEFragmentTopicInvalidTopic),
            ("topic", 5, SEFragmentTopicInvalidTopic),
            ("topic", None, SEFragmentTopicInvalidTopic),
            ("options", "TT-28.1", SEFragmentTopicInvalidOptions),
            ("options", 5, SEFragmentTopicInvalidOptions),
            ("options", ["FastAPI"], SEFragmentTopicInvalidOptions),
            ("options", {"TT-28": [{"label": "FastAPI"}]}, SEFragmentTopicInvalidOptions),
            ("options", {"question": [{"label": "FastAPI"}]}, SEFragmentTopicInvalidOptions),
            ("options", {"TT-28.1": []}, SEFragmentTopicInvalidOptions),
            ("options", {"TT-28.1": "FastAPI"}, SEFragmentTopicInvalidOptions),
            ("options", {"TT-28.1": [{"label": "FastAPI", "recommended": True}]}, SEFragmentTopicInvalidOptions),
            ("options", {"TT-29.1": [{"label": "FastAPI"}]}, SEFragmentTopicInvalidOptions),
            ("options", {"TT-280.1": [{"label": "FastAPI"}]}, SEFragmentTopicInvalidOptions),
            ("options", [{"question_id": "TT-28", "options": [{"label": "x"}]}], SEFragmentTopicInvalidOptions),
            ("options", [{"question_id": "TT-28.1", "options": []}], SEFragmentTopicInvalidOptions),
            ("options", [{"question_id": "TT-29.1", "options": [{"label": "x"}]}], SEFragmentTopicInvalidOptions),
            (
                "options",
                [{"question_id": "TT-28.1", "options": [{"label": "x", "recommended": True}]}],
                SEFragmentTopicInvalidOptions,
            ),
            (
                "options",
                [
                    {"question_id": "TT-28.1", "options": [{"label": "x"}]},
                    {"question_id": "TT-28.1", "options": [{"label": "y"}]},
                ],
                SEFragmentTopicInvalidOptions,
            ),
            ("questions", "TT-28.6", SEFragmentTopicInvalidQuestions),
            ("questions", 5, SEFragmentTopicInvalidQuestions),
            ("questions", {"id": "TT-28.6"}, SEFragmentTopicInvalidQuestions),
            ("questions", [a_question("TT-29.6")], SEFragmentTopicInvalidQuestions),
            ("questions", [a_question("TT-280.6")], SEFragmentTopicInvalidQuestions),
            ("questions", [a_question(condition="language:fr")], SEFragmentTopicInvalidQuestions),
            ("questions", [a_question("TT-28.6"), a_question("TT-28.6")], SEFragmentTopicInvalidQuestions),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_fragment_topic()
        data[field] = value

        with pytest.raises(exception):
            FragmentTopic.model_validate(data)

    @pytest.mark.parametrize(
        "data",
        [
            {"topic": "TT-28"},
            {"topic": "TT-28", "options": {}},
            {"topic": "TT-28", "questions": []},
            {"topic": "TT-28", "options": {}, "questions": []},
            {"topic": "TT-28", "options": None, "questions": None},
        ],
    )
    def test_a_topic_that_adds_nothing_is_refused(self, data: Dict[str, JsonValue]) -> None:
        with pytest.raises(SEFragmentTopicEmpty):
            FragmentTopic.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = a_fragment_topic()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            FragmentTopic.model_validate(data)

    def test_a_missing_topic_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            FragmentTopic.model_validate({"options": {"TT-28.1": [{"label": "FastAPI"}]}})

    def test_the_model_is_frozen(self) -> None:
        fragment_topic = FragmentTopic.model_validate(a_fragment_topic())

        with pytest.raises(ValidationError):
            fragment_topic.topic = "TT-29"

    def test_round_trip(self) -> None:
        fragment_topic = FragmentTopic.model_validate(a_fragment_topic(questions=[a_question()]))

        assert FragmentTopic.model_validate(fragment_topic.model_dump()) == fragment_topic
        assert FragmentTopic.model_validate(fragment_topic.model_dump(by_alias=True)) == fragment_topic
        assert FragmentTopic.model_validate_json(fragment_topic.model_dump_json(by_alias=True)) == fragment_topic

    @pytest.mark.parametrize(
        "options",
        [
            [{"question_id": "TT-28.1", "options": [{"label": "FastAPI"}]}],
            [{"question-id": "TT-28.1", "options": [{"label": "FastAPI"}]}],
        ],
    )
    def test_options_are_accepted_as_a_list_of_mappings(self, options: List[JsonValue]) -> None:
        fragment_topic = FragmentTopic.model_validate(a_fragment_topic(options=options))

        assert fragment_topic == FragmentTopic.model_validate(a_fragment_topic())

    def test_options_are_accepted_as_a_list_of_question_options(self) -> None:
        entry = QuestionOptions(question_id="TT-28.1", options=[TopicOption(label="FastAPI")])

        fragment_topic = FragmentTopic(topic="TT-28", options=[entry])

        assert fragment_topic == FragmentTopic.model_validate(a_fragment_topic())

    def test_the_options_are_dumped_as_the_mapping_of_the_file(self) -> None:
        fragment_topic = FragmentTopic.model_validate(a_fragment_topic())
        expected = {"TT-28.1": [{"label": "FastAPI", "recommended": False, "added-by": None}]}

        assert fragment_topic.model_dump()["options"] == expected
        assert fragment_topic.model_dump(mode="json", by_alias=True)["options"] == expected
        assert fragment_topic.model_dump_json() == (
            '{"topic":"TT-28","options":{"TT-28.1":[{"label":"FastAPI","recommended":false,"added-by":null}]},'
            '"questions":[]}'
        )

    def test_the_options_of_the_shipped_fragments_are_read_and_dumped_back_unchanged(self) -> None:
        checked = 0
        packs = AppConfigFile().section("pack")
        assert isinstance(packs, dict)
        for pack in packs.values():
            assert isinstance(pack, dict)
            interview = pack.get("interview", {})
            assert isinstance(interview, dict)
            topics = interview.get("topics", [])
            assert isinstance(topics, list)
            for topic in topics:
                assert isinstance(topic, dict)
                written = topic.get("options")
                if not written:
                    continue
                assert isinstance(written, dict)
                dumped = FragmentTopic.model_validate(topic).model_dump(mode="json", by_alias=True)["options"]
                expected = {}
                for question_id, items in written.items():
                    assert isinstance(items, list)
                    expected[question_id] = [TopicOption.model_validate(item).model_dump(mode="json") for item in items]
                assert list(dumped) == list(written)
                assert dumped == expected
                checked += 1

        assert checked > 0

    def test_an_added_question_may_hold_a_recommended_first_option(self) -> None:
        fragment_topic = FragmentTopic.model_validate(a_fragment_topic(questions=[a_question(recommended=True)]))

        options = fragment_topic.questions[0].options
        assert options[0].recommended is True
        assert options[1].recommended is False

    @pytest.mark.parametrize(
        "exception",
        [
            SEFragmentTopicEmpty,
            SEFragmentTopicInvalidOptions,
            SEFragmentTopicInvalidQuestions,
            SEFragmentTopicInvalidTopic,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidFragmentTopicException)
        assert issubclass(SEInvalidFragmentTopicException, SEInvalidModelException)

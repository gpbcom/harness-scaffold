from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.setup.interview.topic.enums import PageKind, TopicGroup, TopicPart
from hscaffold.model.module.setup.interview.topic.exception import (
    SEInvalidTopicException,
    SETopicInvalidBecomes,
    SETopicInvalidCondition,
    SETopicInvalidGroup,
    SETopicInvalidId,
    SETopicInvalidPart,
    SETopicInvalidQuestions,
    SETopicInvalidSets,
    SETopicInvalidTitle,
)
from hscaffold.model.module.setup.interview.topic.topic import Topic


def _question(question_id: str) -> Dict[str, JsonValue]:
    return {"id": question_id, "text": "Use it?", "options": [{"label": "Yes", "recommended": True}, {"label": "No"}]}


def _data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "id": "TT-29",
        "part": "technical",
        "group": "quality",
        "title": "Testing",
        "condition": "always",
        "questions": [_question("TT-29.1")],
        "becomes": ["rule"],
    }
    data.update(changes)
    return data


def _functional(**changes: JsonValue) -> Dict[str, JsonValue]:
    data = _data(id="FT-06", part="functional", group=None, questions=[_question("FT-06.1")])
    data.update(changes)
    return data


class TestTopic:
    def test_defaults(self) -> None:
        topic = Topic.model_validate(_functional())

        assert topic.group is None
        assert topic.sets == []

    def test_full_valid_construction(self) -> None:
        topic = Topic.model_validate(
            _data(
                title=" Testing ",
                condition="gui and answer:FT-06",
                sets=["gui.interfaces", "project.name"],
                becomes=["rule", "non-functional"],
            )
        )

        assert topic.id == "TT-29"
        assert topic.part is TopicPart.TECHNICAL
        assert topic.group is TopicGroup.QUALITY
        assert topic.title == "Testing"
        assert topic.sets == ["gui.interfaces", "project.name"]
        assert topic.becomes == [PageKind.RULE, PageKind.NON_FUNCTIONAL]

    def test_none_becomes_the_default(self) -> None:
        topic = Topic.model_validate(_functional(sets=None, group=None))

        assert topic.sets == []
        assert topic.group is None

    @pytest.mark.parametrize(
        ("changes", "error"),
        [
            ({"id": "XX-01"}, SETopicInvalidId),
            ({"id": "TT-1"}, SETopicInvalidId),
            ({"id": 5}, SETopicInvalidId),
            ({"part": "both"}, SETopicInvalidPart),
            ({"part": "Technical"}, SETopicInvalidPart),
            ({"group": "unknown"}, SETopicInvalidGroup),
            ({"title": ""}, SETopicInvalidTitle),
            ({"title": 4}, SETopicInvalidTitle),
            ({"condition": "sometimes"}, SETopicInvalidCondition),
            ({"condition": ""}, SETopicInvalidCondition),
            ({"questions": []}, SETopicInvalidQuestions),
            ({"questions": "TT-29.1"}, SETopicInvalidQuestions),
            ({"sets": ["colour.x"]}, SETopicInvalidSets),
            ({"sets": [""]}, SETopicInvalidSets),
            ({"sets": ["gui", "gui"]}, SETopicInvalidSets),
            ({"becomes": []}, SETopicInvalidBecomes),
            ({"becomes": ["page"]}, SETopicInvalidBecomes),
            ({"becomes": ["rule", "rule"]}, SETopicInvalidBecomes),
        ],
    )
    def test_rejects_bad_values(self, changes: Dict[str, JsonValue], error: Type[SEInvalidTopicException]) -> None:
        with pytest.raises(error):
            Topic.model_validate(_data(**changes))

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            Topic.model_validate(_data(colour="red"))

    @pytest.mark.parametrize("missing", ["id", "part", "title", "condition", "questions", "becomes"])
    def test_a_missing_required_key_is_refused(self, missing: str) -> None:
        data = _data()
        del data[missing]

        with pytest.raises(ValidationError):
            Topic.model_validate(data)

    def test_round_trip(self) -> None:
        topic = Topic.model_validate(_data(sets=["gui.interfaces"]))

        assert Topic.model_validate(topic.model_dump(by_alias=True)) == topic

    def test_an_ft_id_with_part_technical_is_refused(self) -> None:
        with pytest.raises(SETopicInvalidPart):
            Topic.model_validate(_data(id="FT-06", questions=[_question("FT-06.1")]))

    def test_a_tt_id_with_part_functional_is_refused(self) -> None:
        with pytest.raises(SETopicInvalidPart):
            Topic.model_validate(_data(part="functional", group=None))

    def test_a_technical_topic_without_a_group_is_refused(self) -> None:
        with pytest.raises(SETopicInvalidGroup):
            Topic.model_validate(_data(group=None))

    def test_a_functional_topic_with_a_group_is_refused(self) -> None:
        with pytest.raises(SETopicInvalidGroup):
            Topic.model_validate(_functional(group="quality"))

    def test_a_question_id_of_another_topic_is_refused(self) -> None:
        with pytest.raises(SETopicInvalidQuestions):
            Topic.model_validate(_data(questions=[_question("TT-30.1")]))

    def test_a_question_id_twice_is_refused(self) -> None:
        with pytest.raises(SETopicInvalidQuestions):
            Topic.model_validate(_data(questions=[_question("TT-29.1"), _question("TT-29.1")]))

    @pytest.mark.parametrize("key", ["gui", "gui.interfaces", "modules[0]"])
    def test_a_sets_key_under_a_harness_key_is_accepted(self, key: str) -> None:
        assert Topic.model_validate(_data(sets=[key])).sets == [key]

    def test_a_title_of_80_characters_is_accepted_and_81_refused(self) -> None:
        assert len(Topic.model_validate(_data(title="a" * 80)).title) == 80
        with pytest.raises(SETopicInvalidTitle):
            Topic.model_validate(_data(title="a" * 81))

    def test_an_unknown_condition_term_is_refused(self) -> None:
        with pytest.raises(SETopicInvalidCondition):
            Topic.model_validate(_data(condition="gui and module:unknown"))

    def test_question_returns_the_question_of_that_id(self) -> None:
        topic = Topic.model_validate(_data(questions=[_question("TT-29.1"), _question("TT-29.2")]))

        found = topic.question("TT-29.2")

        assert found is not None
        assert found.id == "TT-29.2"

    def test_question_returns_none_for_an_unknown_id(self) -> None:
        topic = Topic.model_validate(_data())

        assert topic.question("TT-29.9") is None

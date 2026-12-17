from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.module.setup.interview.catalog.catalog import Catalog
from hscaffold.model.module.setup.interview.catalog.exception import (
    SECatalogDuplicateId,
    SECatalogDuplicateTitle,
    SECatalogInvalidTopics,
    SECatalogInvalidVersion,
    SECatalogLateAnswer,
)
from hscaffold.model.module.setup.interview.topic.enums import TopicGroup, TopicPart


def a_topic(
    topic_id: str,
    part: str = "functional",
    title: str = "",
    condition: str = "always",
    question_condition: str = "",
) -> Dict[str, JsonValue]:
    question: Dict[str, JsonValue] = {
        "id": f"{topic_id}.1",
        "text": "Which option?",
        "options": [{"label": "The first one", "recommended": True}],
    }
    if question_condition:
        question["condition"] = question_condition
    topic: Dict[str, JsonValue] = {
        "id": topic_id,
        "part": part,
        "title": title or f"Title of {topic_id}",
        "condition": condition,
        "sets": ["project.name"],
        "becomes": ["vision"],
        "questions": [question],
    }
    if part == "technical":
        topic["group"] = "conventions"
    return topic


def a_catalog(topics: Optional[List[Dict[str, JsonValue]]] = None) -> Dict[str, JsonValue]:
    default = [a_topic("FT-01"), a_topic("TT-01", part="technical")]
    chosen = topics if topics is not None else default
    return {"version": "0.1.0.dev0", "topics": list(chosen)}


class TestCatalog:
    def test_defaults(self) -> None:
        catalog = Catalog.model_validate(a_catalog())

        assert catalog.version == "0.1.0.dev0"
        assert len(catalog.topics) == 2

    def test_full_valid_construction(self) -> None:
        catalog = Catalog.model_validate(a_catalog())

        assert [topic.id for topic in catalog.topics] == ["FT-01", "TT-01"]
        assert catalog.topics[0].part == TopicPart.FUNCTIONAL
        assert catalog.topics[1].part == TopicPart.TECHNICAL
        assert catalog.topics[1].group == TopicGroup.CONVENTIONS
        assert catalog.topics[0].questions[0].options[0].recommended is True

    @pytest.mark.parametrize(
        ("key", "error"),
        [("version", SECatalogInvalidVersion), ("topics", SECatalogInvalidTopics)],
    )
    def test_none_becomes_the_default(self, key: str, error: Type[SEInvalidModelException]) -> None:
        data = a_catalog()
        data[key] = None

        with pytest.raises(error):
            Catalog.model_validate(data)

    @pytest.mark.parametrize(
        ("key", "value", "error"),
        [
            ("version", "", SECatalogInvalidVersion),
            ("version", "   ", SECatalogInvalidVersion),
            ("version", 1, SECatalogInvalidVersion),
            ("version", True, SECatalogInvalidVersion),
            ("topics", [], SECatalogInvalidTopics),
            ("topics", "FT-01", SECatalogInvalidTopics),
            ("topics", {}, SECatalogInvalidTopics),
        ],
    )
    def test_rejects_bad_values(self, key: str, value: JsonValue, error: Type[SEInvalidModelException]) -> None:
        data = a_catalog()
        data[key] = value

        with pytest.raises(error):
            Catalog.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = a_catalog()
        data["surprise"] = 1

        with pytest.raises(ValidationError):
            Catalog.model_validate(data)

    def test_a_missing_version_is_refused(self) -> None:
        data = a_catalog()
        del data["version"]

        with pytest.raises(ValidationError):
            Catalog.model_validate(data)

    def test_the_version_is_stripped(self) -> None:
        data = a_catalog()
        data["version"] = "  0.2.0  "

        assert Catalog.model_validate(data).version == "0.2.0"

    def test_round_trip(self) -> None:
        catalog = Catalog.model_validate(a_catalog())

        dumped = catalog.model_dump(mode="json", by_alias=True)

        assert Catalog.model_validate(dumped) == catalog

    def test_a_technical_topic_before_a_functional_one_is_refused(self) -> None:
        topics = [a_topic("TT-01", part="technical"), a_topic("FT-01")]

        with pytest.raises(SECatalogInvalidTopics):
            Catalog.model_validate(a_catalog(topics))

    def test_an_id_twice_is_refused(self) -> None:
        topics = [a_topic("FT-01"), a_topic("FT-01", title="Another title")]

        with pytest.raises(SECatalogDuplicateId) as caught:
            Catalog.model_validate(a_catalog(topics))

        assert "FT-01" in str(caught.value)

    def test_a_title_twice_is_refused(self) -> None:
        topics = [a_topic("FT-01", title="Same title"), a_topic("FT-02", title="Same title")]

        with pytest.raises(SECatalogDuplicateTitle) as caught:
            Catalog.model_validate(a_catalog(topics))

        assert "Same title" in str(caught.value)

    def test_a_topic_condition_naming_a_later_topic_is_refused(self) -> None:
        topics = [a_topic("FT-01", condition="answer:FT-02"), a_topic("FT-02")]

        with pytest.raises(SECatalogLateAnswer) as caught:
            Catalog.model_validate(a_catalog(topics))

        assert "FT-01" in str(caught.value)
        assert "FT-02" in str(caught.value)

    def test_a_topic_condition_naming_an_earlier_topic_is_accepted(self) -> None:
        topics = [a_topic("FT-01"), a_topic("FT-02", condition="answer:FT-01")]

        assert Catalog.model_validate(a_catalog(topics)).ids == frozenset({"FT-01", "FT-02"})

    def test_a_question_condition_naming_an_unknown_topic_is_refused(self) -> None:
        topics = [a_topic("FT-01", question_condition="answer:FT-99")]

        with pytest.raises(SECatalogLateAnswer) as caught:
            Catalog.model_validate(a_catalog(topics))

        assert "FT-99" in str(caught.value)

    def test_a_question_condition_naming_a_later_topic_is_refused(self) -> None:
        topics = [a_topic("FT-01", question_condition="answer:FT-02"), a_topic("FT-02")]

        with pytest.raises(SECatalogLateAnswer):
            Catalog.model_validate(a_catalog(topics))

    def test_topic_returns_the_topic_of_that_id(self) -> None:
        catalog = Catalog.model_validate(a_catalog())

        topic = catalog.topic("TT-01")

        assert topic is not None
        assert topic.id == "TT-01"

    def test_topic_returns_none_for_an_unknown_id(self) -> None:
        assert Catalog.model_validate(a_catalog()).topic("FT-99") is None

    def test_functional_and_technical_keep_the_order(self) -> None:
        topics = [
            a_topic("FT-02"),
            a_topic("FT-01"),
            a_topic("TT-03", part="technical"),
            a_topic("TT-02", part="technical"),
        ]

        catalog = Catalog.model_validate(a_catalog(topics))

        assert [topic.id for topic in catalog.functional] == ["FT-02", "FT-01"]
        assert [topic.id for topic in catalog.technical] == ["TT-03", "TT-02"]

    def test_ids_holds_every_id(self) -> None:
        assert Catalog.model_validate(a_catalog()).ids == frozenset({"FT-01", "TT-01"})

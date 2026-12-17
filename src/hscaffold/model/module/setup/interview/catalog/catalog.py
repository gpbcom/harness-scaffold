from __future__ import annotations

# Standard library imports
from typing import Dict, FrozenSet, List, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.setup.interview.catalog.exception import (
    SECatalogDuplicateId,
    SECatalogDuplicateTitle,
    SECatalogInvalidTopics,
    SECatalogInvalidVersion,
    SECatalogLateAnswer,
)
from hscaffold.model.module.setup.interview.model import InterviewModel
from hscaffold.model.module.setup.interview.topic.condition.condition import TopicCondition
from hscaffold.model.module.setup.interview.topic.enums import TopicPart
from hscaffold.model.module.setup.interview.topic.topic import Topic


class Catalog(InterviewModel):
    """The question catalogue (E-F11-02), functional part first.

    Attributes:
        version (str): The version of the catalogue.
        topics (List[Topic]): The topics, at least one, in the order they are asked.
    """

    version: str = Field(description="The version of the catalogue.")
    topics: List[Topic] = Field(description="The topics, in the order they are asked.")

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> str:
        """Check the version.

        Args:
            value (JsonValue): The raw version.

        Returns:
            str: The stripped version.

        Raises:
            SECatalogInvalidVersion: If it is not a text with a character in it.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SECatalogInvalidVersion(f"Invalid version: {value!r}.", "Must be a text that is not empty.")

    @field_validator("topics", mode="before")
    def validate_topics(cls, value: JsonValue) -> JsonValue:
        """Check that the topics are a list of at least one.

        Args:
            value (JsonValue): The raw topics.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SECatalogInvalidTopics: If it is not a list of at least one topic.
        """
        if isinstance(value, list) and value:
            return value
        raise SECatalogInvalidTopics(f"Invalid topics: {value!r}.", "Must be a list of at least one topic.")

    @model_validator(mode="after")
    def validate_catalog(self) -> Catalog:  # noqa: N804
        """Check the rules that span several topics.

        Returns:
            The model, once checked.

        Raises:
            SECatalogInvalidTopics: If a functional topic comes after a technical one.
            SECatalogDuplicateId: If two topics share an ID.
            SECatalogDuplicateTitle: If two topics share a title.
            SECatalogLateAnswer: If a condition names an answer that is not asked before its topic.
        """
        parts = [topic.part for topic in self.topics]
        first_technical = parts.index(TopicPart.TECHNICAL) if TopicPart.TECHNICAL in parts else len(parts)
        if TopicPart.FUNCTIONAL in parts[first_technical:]:
            raise SECatalogInvalidTopics(
                "Invalid topics: a functional topic comes after a technical one.",
                "Must ask every functional topic before every technical one.",
            )
        position: Dict[str, int] = {}
        titles: Dict[str, int] = {}
        for index, topic in enumerate(self.topics):
            if topic.id in position:
                raise SECatalogDuplicateId(f"Duplicate id: {topic.id!r}.", "Must give each topic its own id.")
            if topic.title in titles:
                raise SECatalogDuplicateTitle(
                    f"Duplicate title: {topic.title!r}.", "Must give each topic its own title."
                )
            position[topic.id] = index
            titles[topic.title] = index
        for index, topic in enumerate(self.topics):
            conditions = [topic.condition] + [
                question.condition for question in topic.questions if question.condition is not None
            ]
            for expression in conditions:
                for answer in TopicCondition.answers(expression):
                    if position.get(answer, len(self.topics)) >= index:
                        raise SECatalogLateAnswer(
                            f"Late answer: topic {topic.id!r} depends on {answer!r}.",
                            "Must name a topic that is placed before it.",
                        )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def functional(self) -> List[Topic]:
        """List the functional topics.

        Returns:
            List[Topic]: The functional topics, in order.
        """
        return [topic for topic in self.topics if topic.part is TopicPart.FUNCTIONAL]

    @property
    def technical(self) -> List[Topic]:
        """List the technical topics.

        Returns:
            List[Topic]: The technical topics, in order.
        """
        return [topic for topic in self.topics if topic.part is TopicPart.TECHNICAL]

    @property
    def ids(self) -> FrozenSet[str]:
        """List the IDs of the topics.

        Returns:
            FrozenSet[str]: Every topic ID.
        """
        return frozenset(topic.id for topic in self.topics)

    def topic(self, topic_id: str) -> Optional[Topic]:
        """Find one topic.

        Args:
            topic_id (str): The ID of the topic.

        Returns:
            Optional[Topic]: The topic of that ID, or None.
        """
        return next((topic for topic in self.topics if topic.id == topic_id), None)

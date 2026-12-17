from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.setup.interview.fragment.exception import SEFragmentDuplicateTopic, SEFragmentInvalidTopics
from hscaffold.model.module.setup.interview.fragment.topic.topic import FragmentTopic
from hscaffold.model.module.setup.interview.model import InterviewModel


class Fragment(InterviewModel):
    """The interview.yaml of one language pack: what it adds to the topics of the catalogue.

    Attributes:
        topics (List[FragmentTopic]): The topics the pack adds to, at least one, each named once.
    """

    topics: List[FragmentTopic] = Field(description="The topics the pack adds to.")

    @field_validator("topics", mode="before")
    def validate_topics(cls, value: JsonValue) -> JsonValue:
        """Check that the topics are a list of at least one.

        Args:
            value (JsonValue): The raw topics.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEFragmentInvalidTopics: If it is not a list of at least one topic.
        """
        if isinstance(value, list) and value:
            return value
        raise SEFragmentInvalidTopics(f"Invalid topics: {value!r}.", "Must be a list of at least one topic.")

    @model_validator(mode="after")
    def validate_fragment(self) -> Fragment:  # noqa: N804
        """Check that no topic is named twice.

        Returns:
            Fragment: The model.

        Raises:
            SEFragmentDuplicateTopic: If a topic is named twice.
        """
        seen: List[str] = []
        for fragment_topic in self.topics:
            if fragment_topic.topic in seen:
                raise SEFragmentDuplicateTopic(
                    f"Duplicate topic: {fragment_topic.topic!r}.",
                    "Must name each topic once.",
                )
            seen.append(fragment_topic.topic)
        return self

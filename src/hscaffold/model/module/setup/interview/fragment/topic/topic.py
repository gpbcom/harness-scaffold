from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.setup.interview.fragment.topic.exception import (
    SEFragmentTopicEmpty,
    SEFragmentTopicInvalidOptions,
    SEFragmentTopicInvalidQuestions,
    SEFragmentTopicInvalidTopic,
)
from hscaffold.model.module.setup.interview.model import InterviewModel
from hscaffold.model.module.setup.interview.topic.condition.condition import TopicCondition
from hscaffold.model.module.setup.interview.topic.option.option import TopicOption
from hscaffold.model.module.setup.interview.topic.question.question import TopicQuestion


class FragmentTopic(InterviewModel):
    """What one language pack adds to one topic of the catalogue, and never removes.

    Attributes:
        topic (str): The ID of the topic, such as ``TT-28``.
        options (Dict[str, List[TopicOption]]): The options added to existing questions, by question ID.
        questions (List[TopicQuestion]): The questions added to the topic.
    """

    topic: str = Field(description="The ID of the topic.")
    options: Dict[str, List[TopicOption]] = Field(
        default_factory=dict, description="The options added to existing questions, by question ID."
    )
    questions: List[TopicQuestion] = Field(default_factory=list, description="The questions added to the topic.")

    @field_validator("topic", mode="before")
    def validate_topic(cls, value: JsonValue) -> str:
        """Check the topic ID.

        Args:
            value (JsonValue): The raw topic ID.

        Returns:
            str: The stripped topic ID.

        Raises:
            SEFragmentTopicInvalidTopic: If it is not a topic ID.
        """
        if isinstance(value, str) and TopicCondition.TOPIC_ID.match(value.strip()):
            return value.strip()
        raise SEFragmentTopicInvalidTopic(f"Invalid topic: {value!r}.", "Must look like TT-28 or FT-06.")

    @field_validator("options", mode="before")
    def validate_options(cls, value: JsonValue) -> JsonValue:
        """Check the shape of the added options.

        Args:
            value (JsonValue): The raw options.

        Returns:
            JsonValue: The mapping, or an empty one for None, whose items the model then validates.

        Raises:
            SEFragmentTopicInvalidOptions: If it is not a mapping of question IDs to lists of options.
        """
        if value is None:
            return {}
        if isinstance(value, dict) and all(
            isinstance(key, str) and TopicCondition.QUESTION_ID.match(key) and isinstance(items, list) and items
            for key, items in value.items()
        ):
            return value
        raise SEFragmentTopicInvalidOptions(
            f"Invalid options: {value!r}.",
            "Must map question IDs such as TT-28.1 to lists of at least one option.",
        )

    @field_validator("questions", mode="before")
    def validate_questions(cls, value: JsonValue) -> JsonValue:
        """Check the shape of the added questions.

        Args:
            value (JsonValue): The raw questions.

        Returns:
            JsonValue: The list, or an empty one for None, whose items the model then validates.

        Raises:
            SEFragmentTopicInvalidQuestions: If it is not a list.
        """
        if value is None:
            return []
        if isinstance(value, list):
            return value
        raise SEFragmentTopicInvalidQuestions(f"Invalid questions: {value!r}.", "Must be a list of questions.")

    @model_validator(mode="after")
    def validate_fragment_topic(self) -> FragmentTopic:  # noqa: N804
        """Check that the topic adds something, only to itself, and never a recommendation or a condition.

        Returns:
            FragmentTopic: The model.

        Raises:
            SEFragmentTopicInvalidOptions: If an option is recommended or aimed at another topic.
            SEFragmentTopicInvalidQuestions: If a question has a condition, another topic or a repeated ID.
            SEFragmentTopicEmpty: If it adds no option and no question.
        """
        prefix = f"{self.topic}."
        for key, items in self.options.items():
            if not key.startswith(prefix) or any(option.recommended for option in items):
                raise SEFragmentTopicInvalidOptions(
                    f"Invalid options: {key!r}.",
                    f"Must belong to {self.topic} and none may be recommended.",
                )
        seen: List[str] = []
        for question in self.questions:
            if not question.id.startswith(prefix) or question.condition is not None or question.id in seen:
                raise SEFragmentTopicInvalidQuestions(
                    f"Invalid question: {question.id!r}.",
                    f"Must belong to {self.topic}, be new and have no condition.",
                )
            seen.append(question.id)
        if not self.options and not self.questions:
            raise SEFragmentTopicEmpty(
                f"Nothing added to {self.topic}.",
                "Must add at least one option or one question.",
            )
        return self

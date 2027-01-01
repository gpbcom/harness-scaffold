from __future__ import annotations

# Standard library imports
from typing import Dict, List, Union

# Third-party imports
from pydantic import Field, JsonValue, ValidationError, field_serializer, field_validator, model_validator

# First-party imports
from hscaffold.model.module.setup.interview.fragment.topic.exception import (
    SEFragmentTopicEmpty,
    SEFragmentTopicInvalidOptions,
    SEFragmentTopicInvalidQuestions,
    SEFragmentTopicInvalidTopic,
)
from hscaffold.model.module.setup.interview.fragment.topic.question.exception import (
    SEInvalidQuestionOptionsException,
)
from hscaffold.model.module.setup.interview.fragment.topic.question.question import QuestionOptions
from hscaffold.model.module.setup.interview.model import InterviewModel
from hscaffold.model.module.setup.interview.topic.condition.condition import TopicCondition
from hscaffold.model.module.setup.interview.topic.option.option import TopicOption
from hscaffold.model.module.setup.interview.topic.question.question import TopicQuestion


class FragmentTopic(InterviewModel):
    """What one language pack adds to one topic of the catalogue, and never removes.

    Attributes:
        topic (str): The ID of the topic, such as ``TT-28``.
        options (List[QuestionOptions]): The options added to existing questions, each question ID once, dumped as the
            mapping of question ID to options.
        questions (List[TopicQuestion]): The questions added to the topic.
    """

    topic: str = Field(description="The ID of the topic.")
    options: List[QuestionOptions] = Field(
        default=[], description="The options added to existing questions, by question ID."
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
    def validate_options(cls, value: Union[JsonValue, List[QuestionOptions]]) -> List[QuestionOptions]:
        """Read the added options from a mapping of question ID to options or from a list of entries.

        Args:
            value (Union[JsonValue, List[QuestionOptions]]): The raw options.

        Returns:
            List[QuestionOptions]: The entries, in their order, or an empty list for None.

        Raises:
            SEFragmentTopicInvalidOptions: If it does not give each question ID, once, a list of at least one option.
        """
        if value is None:
            return []
        refusal = SEFragmentTopicInvalidOptions(
            f"Invalid options: {value!r}.",  # noqa: E501
            "Must map question IDs such as TT-28.1 to lists of at least one option.",
        )
        items: List[Union[JsonValue, QuestionOptions]] = []
        if isinstance(value, dict):
            items.extend({"question_id": key, "options": options} for key, options in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise refusal
        try:
            entries = [QuestionOptions.model_validate(item) for item in items]
        except (SEInvalidQuestionOptionsException, ValidationError) as error:
            raise refusal from error
        if not all(TopicCondition.QUESTION_ID.match(entry.question_id) and entry.options for entry in entries):
            raise refusal
        if len({entry.question_id for entry in entries}) != len(entries):
            raise refusal
        return entries

    @field_serializer("options")
    def serialize_options(self, options: List[QuestionOptions]) -> Dict[str, List[TopicOption]]:
        """Write ``options`` back as the mapping of question ID to options.

        Args:
            options (List[QuestionOptions]): The added options of each question.

        Returns:
            Dict[str, List[TopicOption]]: The options of each question ID, in the list's order.
        """
        return {entry.question_id: entry.options for entry in options}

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
        for entry in self.options:
            if not entry.question_id.startswith(prefix) or any(option.recommended for option in entry.options):
                raise SEFragmentTopicInvalidOptions(
                    f"Invalid options: {entry.question_id!r}.",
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

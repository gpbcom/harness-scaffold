from __future__ import annotations

# Standard library imports
from typing import List, Union

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.setup.interview.fragment.topic.question.exception import (
    SEQuestionOptionsInvalidOptions,
    SEQuestionOptionsInvalidQuestionId,
)
from hscaffold.model.module.setup.interview.model import InterviewModel
from hscaffold.model.module.setup.interview.topic.option.option import TopicOption


class QuestionOptions(InterviewModel):
    """The options a language pack adds to one question of the catalogue.

    Attributes:
        question_id (str): The ID of the question, such as ``TT-28.1``.
        options (List[TopicOption]): The added options.
    """

    question_id: str = Field(description="The ID of the question.")
    options: List[TopicOption] = Field(default=[], description="The options added to the question.")

    @field_validator("question_id", mode="before")
    def validate_question_id(cls, value: JsonValue) -> str:
        """Check the question ID.

        Args:
            value (JsonValue): The raw question ID.

        Returns:
            str: The stripped question ID.

        Raises:
            SEQuestionOptionsInvalidQuestionId: If it is not a non-empty string.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEQuestionOptionsInvalidQuestionId(
            f"Invalid question-id: {value!r}.",  # noqa: E501
            "Must be a non-empty string.",
        )

    @field_validator("options", mode="before")
    def validate_options(cls, value: Union[JsonValue, List[TopicOption]]) -> List[Union[JsonValue, TopicOption]]:
        """Check that the options are a list of options or of their mappings.

        Args:
            value (Union[JsonValue, List[TopicOption]]): The raw options.

        Returns:
            List[Union[JsonValue, TopicOption]]: The list, or an empty one for None, whose items the model then
                validates.

        Raises:
            SEQuestionOptionsInvalidOptions: If it is not a list of options or of mappings.
        """
        if value is None:
            return []
        if isinstance(value, list) and all(isinstance(item, (TopicOption, dict)) for item in value):
            return list(value)
        raise SEQuestionOptionsInvalidOptions(
            f"Invalid options: {value!r}.",  # noqa: E501
            "Must be a list of options.",
        )

from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.scenario.ambiguity.exception import (
    SEScenarioAmbiguityInvalidOptions,
    SEScenarioAmbiguityInvalidQuestion,
    SEScenarioAmbiguityInvalidSpecRefs,
)


class ScenarioAmbiguity(QaModel):
    """One question the specifications leave open for a scenario.

    Attributes:
        question (str): What the specifications leave open.
        spec_refs (List[str]): The IDs of the specifications that leave it open, at least one.
        options (List[str]): The readings the specifications allow, at least one.
    """

    question: str = Field(description="What the specifications leave open.")
    spec_refs: List[str] = Field(description="The IDs of the specifications that leave it open.")
    options: List[str] = Field(description="The readings the specifications allow.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("question", mode="before")
    def validate_question(cls, value: JsonValue) -> str:
        """Check that ``question`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped question.

        Raises:
            SEScenarioAmbiguityInvalidQuestion: If the value is no non-empty string.
        """
        text = cls._text(value)
        if text is None:
            raise SEScenarioAmbiguityInvalidQuestion(f"Invalid question: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("spec_refs", mode="before")
    def validate_spec_refs(cls, value: JsonValue) -> List[str]:
        """Check that ``spec_refs`` is a list of at least one specification ID.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The IDs.

        Raises:
            SEScenarioAmbiguityInvalidSpecRefs: If the value is no list of distinct specification IDs.
        """
        ids = cls._spec_ids(value)
        if ids is None:
            raise SEScenarioAmbiguityInvalidSpecRefs(
                f"Invalid spec-refs: {value!r}.", "Must be a list of at least one specification ID."
            )
        return ids

    @field_validator("options", mode="before")
    def validate_options(cls, value: JsonValue) -> List[str]:
        """Check that ``options`` is a list of at least one non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped options.

        Raises:
            SEScenarioAmbiguityInvalidOptions: If the value is no list of non-empty strings.
        """
        texts = cls._texts(value)
        if texts is None:
            raise SEScenarioAmbiguityInvalidOptions(
                f"Invalid options: {value!r}.", "Must be a list of at least one non-empty string."
            )
        return texts

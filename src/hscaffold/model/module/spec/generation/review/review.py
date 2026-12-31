from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.generation.review.exception import (
    SEGenerationReviewInvalidAccepted,
    SEGenerationReviewInvalidUnsourced,
)


class GenerationReview(BaseModel):
    """The answer of the agent that reviews one generated page.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        accepted (bool): Whether the reviewer accepted the page.
        unsourced (List[str]): The statements of the page that the record does not hold.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    accepted: bool = Field(description="Whether the reviewer accepted the page.")
    unsourced: List[str] = Field(default=[], description="The statements of the page that the record does not hold.")

    @field_validator("accepted", mode="before")
    def validate_accepted(cls, value: JsonValue) -> bool:
        """Check that ``accepted`` is a real bool.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEGenerationReviewInvalidAccepted: If the value is no bool.
        """
        if not isinstance(value, bool):
            raise SEGenerationReviewInvalidAccepted(
                f"Invalid accepted: {value!r}.",  # noqa: E501
                "Must be true or false.",
            )
        return value

    @field_validator("unsourced", mode="before")
    def validate_unsourced(cls, value: JsonValue) -> List[str]:
        """Check that ``unsourced`` is a list of non-empty strings, strip them, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped statements.

        Raises:
            SEGenerationReviewInvalidUnsourced: If the value is no list or holds an empty or non-string item.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEGenerationReviewInvalidUnsourced(
                f"Invalid unsourced: {value!r}.",  # noqa: E501
                "Must be a list of strings.",
            )
        statements = []
        for item in value:
            text = item.strip() if isinstance(item, str) else ""
            if not text:
                raise SEGenerationReviewInvalidUnsourced(
                    f"Invalid unsourced[]: {item!r}.",  # noqa: E501
                    "Must be a non-empty string.",
                )
            statements.append(text)
        return statements

from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.ticket.explanation.answer.exception import (
    SEExplanationAnswerInvalidExplain,
    SEExplanationAnswerInvalidImplementation,
)


class ExplanationAnswer(BaseModel):
    """The structured answer of the explainer: the Markdown of the two documents of a ticket (UC-F5-06).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        explain (str): The Markdown of ``EXPLAIN.md``: how the ticket works, file by file.
        implementation (str): The Markdown of ``IMPLEMENTATION.md``: each choice against its alternatives.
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

    explain: str = Field(description="The Markdown of EXPLAIN.md: how the ticket works, file by file.")
    implementation: str = Field(description="The Markdown of IMPLEMENTATION.md: each choice against its alternatives.")

    @field_validator("explain", mode="before")
    def validate_explain(cls, value: JsonValue) -> str:
        """Check that ``explain`` is a non-empty string, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped Markdown.

        Raises:
            SEExplanationAnswerInvalidExplain: If the value is no string, or only blanks.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEExplanationAnswerInvalidExplain(f"Invalid explain: {value!r}.", "Must be a non-empty string.")

    @field_validator("implementation", mode="before")
    def validate_implementation(cls, value: JsonValue) -> str:
        """Check that ``implementation`` is a non-empty string, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped Markdown.

        Raises:
            SEExplanationAnswerInvalidImplementation: If the value is no string, or only blanks.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEExplanationAnswerInvalidImplementation(
            f"Invalid implementation: {value!r}.",
            "Must be a non-empty string.",
        )

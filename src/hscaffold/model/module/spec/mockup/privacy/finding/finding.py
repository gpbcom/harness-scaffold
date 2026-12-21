from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.mockup.privacy.enums import PrivacyKind
from hscaffold.model.module.spec.mockup.privacy.finding.exception import (
    SEPrivacyFindingInvalidKind,
    SEPrivacyFindingInvalidText,
)


class PrivacyFinding(BaseModel):
    """One real-looking personal datum found in the visible text of a mock-up.

    Attributes:
        kind (PrivacyKind): The kind of datum.
        text (str): The text that was found.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: PrivacyKind = Field(description="The kind of datum.")
    text: str = Field(description="The text that was found.")

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> PrivacyKind:
        """Check that ``kind`` is a privacy kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            PrivacyKind: The kind.

        Raises:
            SEPrivacyFindingInvalidKind: If the value is neither a kind nor the value of one.
        """
        if isinstance(value, PrivacyKind):
            return value
        if isinstance(value, str) and value.strip() in set(PrivacyKind):
            return PrivacyKind(value.strip())
        raise SEPrivacyFindingInvalidKind(
            f"Invalid kind: {value!r}.", f"Must be one of {[kind.value for kind in PrivacyKind]}."
        )

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check that ``text`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEPrivacyFindingInvalidText: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPrivacyFindingInvalidText(f"Invalid text: {value!r}.", "Must be a non-empty string.")
        return text

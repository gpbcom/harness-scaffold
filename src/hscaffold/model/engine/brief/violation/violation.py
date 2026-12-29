from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.brief.violation.enums import BriefViolationKind
from hscaffold.model.engine.brief.violation.exception import (
    SEBriefViolationInvalidKind,
    SEBriefViolationInvalidPlaceholder,
    SEBriefViolationInvalidTemplate,
)


class BriefViolation(BaseModel):
    """One fault of a brief template, found by the template check.

    Attributes:
        template (str): The template's path below ``conf/templates``.
        placeholder (str): The name of the untrusted field.
        kind (BriefViolationKind): What is wrong with the field.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    template: str = Field(description="The template's path below conf/templates.")
    placeholder: str = Field(description="The name of the untrusted field.")
    kind: BriefViolationKind = Field(description="What is wrong with the field.")

    ############################
    # Internal Helpers Methods #
    ############################

    def _stripped(self, value: JsonValue) -> Optional[str]:
        """Strip a string and refuse anything else.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped string, or ``None`` when it is no string or is empty once stripped.
        """
        if not isinstance(value, str):
            return None
        return value.strip() or None

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def message(self) -> str:
        """Return the fault on one line.

        Returns:
            str: The template, the placeholder and the kind.
        """
        return f"{self.template}: {self.placeholder}: {self.kind.value}"

    @field_validator("template", mode="before")
    def validate_template(cls, value: JsonValue) -> str:
        """Check that ``template`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped template path.

        Raises:
            SEBriefViolationInvalidTemplate: If the value is no string or is empty.
        """
        text = cls._stripped(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEBriefViolationInvalidTemplate(f"Invalid template: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("placeholder", mode="before")
    def validate_placeholder(cls, value: JsonValue) -> str:
        """Check that ``placeholder`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped placeholder name.

        Raises:
            SEBriefViolationInvalidPlaceholder: If the value is no string or is empty.
        """
        text = cls._stripped(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEBriefViolationInvalidPlaceholder(f"Invalid placeholder: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> BriefViolationKind:
        """Check that ``kind`` is a violation kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            BriefViolationKind: The kind.

        Raises:
            SEBriefViolationInvalidKind: If the value is no violation kind.
        """
        if isinstance(value, BriefViolationKind):
            return value
        allowed = [kind.value for kind in BriefViolationKind]
        if isinstance(value, str) and value in allowed:
            return BriefViolationKind(value)
        raise SEBriefViolationInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

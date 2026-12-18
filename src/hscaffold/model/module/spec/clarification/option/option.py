from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.spec.clarification.edit.edit import ClarificationEdit
from hscaffold.model.module.spec.clarification.option.exception import (
    SEClarificationOptionFreeWithEdit,
    SEClarificationOptionInvalidEdit,
    SEClarificationOptionInvalidFree,
    SEClarificationOptionInvalidLabel,
    SEClarificationOptionInvalidReason,
)


class ClarificationOption(BaseModel):
    """One answer proposed for a clarification question.

    Attributes:
        label (str): What the option says, on one line.
        reason (Optional[str]): Why it is proposed, on one line.
        edit (Optional[ClarificationEdit]): The edit it would make, or ``None`` when it leaves the text as it is.
        free (bool): Whether the person writes the new text of the line.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
        validate_default=True,
    )

    label: str = Field(description="What the option says, on one line.")
    reason: Optional[str] = Field(default=None, description="Why the option is proposed, on one line.")
    edit: Optional[ClarificationEdit] = Field(default=None, description="The edit the option would make, if any.")
    free: bool = Field(default=False, description="Whether the person writes the new text of the line.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("label", mode="before")
    def validate_label(cls, value: JsonValue) -> str:
        """Check that ``label`` is a non-empty one-line string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped label.

        Raises:
            SEClarificationOptionInvalidLabel: If the value is no string, is empty or holds a line break.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or "\r" in text or "\n" in text:
            raise SEClarificationOptionInvalidLabel(f"Invalid label: {value!r}.", "Must be a non-empty single line.")
        return text

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> Optional[str]:
        """Check that ``reason`` is absent or a non-empty one-line string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped reason, or ``None``.

        Raises:
            SEClarificationOptionInvalidReason: If the value is no string, is empty or holds a line break.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text or "\r" in text or "\n" in text:
            raise SEClarificationOptionInvalidReason(f"Invalid reason: {value!r}.", "Must be a non-empty single line.")
        return text

    @field_validator("edit", mode="before")
    def validate_edit(cls, value: JsonValue) -> Optional[ClarificationEdit]:
        """Check that ``edit`` is absent, a ``ClarificationEdit`` or a mapping of one.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[ClarificationEdit]: The edit, or ``None``.

        Raises:
            SEClarificationOptionInvalidEdit: If the value is neither an edit nor a mapping.
        """
        if value is None or isinstance(value, ClarificationEdit):
            return value
        if isinstance(value, dict):
            return ClarificationEdit.model_validate(value)
        raise SEClarificationOptionInvalidEdit(
            f"Invalid edit: {value!r}.", "Must be a clarification edit or a mapping of one."
        )

    @field_validator("free", mode="before")
    def validate_free(cls, value: JsonValue) -> bool:
        """Check that ``free`` is a bool, ``None`` becoming ``False``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEClarificationOptionInvalidFree: If the value is neither ``None`` nor a bool.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEClarificationOptionInvalidFree(f"Invalid free: {value!r}.", "Must be true or false.")
        return value

    @model_validator(mode="after")
    def validate_free_without_edit(self) -> ClarificationOption:  # noqa: N804
        """Check that a free option carries no edit.

        Returns:
            ClarificationOption: The option.

        Raises:
            SEClarificationOptionFreeWithEdit: If ``free`` is set with an ``edit``.
        """
        if self.free and self.edit is not None:
            raise SEClarificationOptionFreeWithEdit(
                "Invalid option: free with an edit.", "Must not carry an edit when the person writes the text."
            )
        return self

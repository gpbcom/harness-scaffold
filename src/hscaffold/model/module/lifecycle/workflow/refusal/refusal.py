from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.module.lifecycle.workflow.refusal.enums import PackRefusalReason
from hscaffold.model.module.lifecycle.workflow.refusal.exception import (
    SEPackRefusalInvalidDetail,
    SEPackRefusalInvalidKind,
    SEPackRefusalInvalidName,
    SEPackRefusalInvalidReason,
)


class PackRefusal(BaseModel):
    """One pack whose update is refused, and why.

    Attributes:
        NAME_PATTERN (ClassVar[str]): The pattern of a pack name, kebab-case, as ``PackPin`` has it.
        kind (PackKind): The kind of content the pack holds.
        name (str): The pack's name, in kebab-case.
        reason (PackRefusalReason): Why the update is refused.
        detail (str): The cause shown to the person, such as the engine range the pack needs.
    """

    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"

    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: PackKind = Field(description="The kind of content the pack holds.")
    name: str = Field(description="The pack's name, in kebab-case.")
    reason: PackRefusalReason = Field(description="Why the update is refused.")
    detail: str = Field(description="The cause shown to the person, such as the engine range the pack needs.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> PackKind:
        """Check that ``kind`` is a pack kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            PackKind: The kind.

        Raises:
            SEPackRefusalInvalidKind: If the value is no kind.
        """
        if isinstance(value, PackKind):
            return value
        allowed = [kind.value for kind in PackKind]
        if isinstance(value, str) and value in allowed:
            return PackKind(value)
        raise SEPackRefusalInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is kebab-case and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEPackRefusalInvalidName: If the value is no string or is not kebab-case.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.match(cls.NAME_PATTERN, text):
            raise SEPackRefusalInvalidName(
                f"Invalid name: {value!r}.", "Must be lower-case words of letters and digits joined by hyphens."
            )
        return text

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> PackRefusalReason:
        """Check that ``reason`` is a refusal reason or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            PackRefusalReason: The reason.

        Raises:
            SEPackRefusalInvalidReason: If the value is no reason.
        """
        if isinstance(value, PackRefusalReason):
            return value
        allowed = [reason.value for reason in PackRefusalReason]
        if isinstance(value, str) and value in allowed:
            return PackRefusalReason(value)
        raise SEPackRefusalInvalidReason(f"Invalid reason: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("detail", mode="before")
    def validate_detail(cls, value: JsonValue) -> str:
        """Check that ``detail`` is a non-empty text and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped detail.

        Raises:
            SEPackRefusalInvalidDetail: If the value is no non-empty string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPackRefusalInvalidDetail(f"Invalid detail: {value!r}.", "Must be a non-empty text.")
        return text

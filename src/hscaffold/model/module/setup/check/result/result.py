from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.setup.check.result.enums import CheckStatus
from hscaffold.model.module.setup.check.result.exception import (
    SECheckResultInvalidDetail,
    SECheckResultInvalidName,
    SECheckResultInvalidRequired,
    SECheckResultInvalidStatus,
)


class CheckResult(BaseModel):
    """The result of one machine check of the wizard.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        name (str): The name of the check.
        status (CheckStatus): The outcome of the check.
        detail (str): What the check found, possibly empty.
        required (bool): Whether the wizard cannot go on when the check fails.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(description="The name of the check.")
    status: CheckStatus = Field(description="The outcome of the check.")
    detail: str = Field(default="", description="What the check found, possibly empty.")
    required: bool = Field(default=True, description="Whether the wizard cannot go on when the check fails.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SECheckResultInvalidName: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECheckResultInvalidName(f"Invalid name: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("status", mode="before")
    def validate_status(cls, value: JsonValue) -> CheckStatus:
        """Check that ``status`` is a CheckStatus or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            CheckStatus: The member.

        Raises:
            SECheckResultInvalidStatus: If the value is no CheckStatus.
        """
        if isinstance(value, CheckStatus):
            return value
        allowed = [member.value for member in CheckStatus]
        text = value.strip() if isinstance(value, str) else None
        if text in allowed:
            return CheckStatus(text)
        raise SECheckResultInvalidStatus(f"Invalid status: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("detail", mode="before")
    def validate_detail(cls, value: JsonValue) -> str:
        """Check that ``detail`` is a string, strip it, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text, possibly empty.

        Raises:
            SECheckResultInvalidDetail: If the value is no string.
        """
        if value is None:
            return ""
        if isinstance(value, str):
            return value.strip()
        raise SECheckResultInvalidDetail(f"Invalid detail: {value!r}.", "Must be a string, possibly empty.")

    @field_validator("required", mode="before")
    def validate_required(cls, value: JsonValue) -> bool:
        """Check that ``required`` is a bool, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SECheckResultInvalidRequired: If the value is no bool.
        """
        if value is None:
            return True
        if isinstance(value, bool):
            return value
        raise SECheckResultInvalidRequired(f"Invalid required: {value!r}.", "Must be true or false.")

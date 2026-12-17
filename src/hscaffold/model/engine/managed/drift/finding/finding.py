from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.managed.drift.finding.enums import DriftState
from hscaffold.model.engine.managed.drift.finding.exception import (
    SEDriftFindingInvalidDetail,
    SEDriftFindingInvalidPath,
    SEDriftFindingInvalidState,
)


class DriftFinding(BaseModel):
    """One managed file that failed the drift check.

    Attributes:
        path (str): The managed file's path relative to the scope's root, with ``/``.
        state (DriftState): How the file failed the check.
        detail (Optional[str]): The system's reason for an unreadable file, or the name of one drifted key of a
            settings file.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    path: str = Field(description="The managed file's path relative to the scope's root, with /.")
    state: DriftState = Field(description="How the file failed the drift check.")
    detail: Optional[str] = Field(
        default=None,
        description="The system's reason for an unreadable file, or the name of one drifted key of a settings file.",
    )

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

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEDriftFindingInvalidPath: If the value is no string or is empty.
        """
        text = cls._stripped(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEDriftFindingInvalidPath(f"Invalid path: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> DriftState:
        """Check that ``state`` is a drift state or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            DriftState: The state.

        Raises:
            SEDriftFindingInvalidState: If the value is no drift state.
        """
        if isinstance(value, DriftState):
            return value
        allowed = [state.value for state in DriftState]
        if isinstance(value, str) and value in allowed:
            return DriftState(value)
        raise SEDriftFindingInvalidState(f"Invalid state: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("detail", mode="before")
    def validate_detail(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``detail`` is a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped detail.

        Raises:
            SEDriftFindingInvalidDetail: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = cls._stripped(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEDriftFindingInvalidDetail(f"Invalid detail: {value!r}.", "Must be a non-empty string or None.")
        return text

from __future__ import annotations

# Standard library imports
from datetime import datetime
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.git.enums import CheckState
from hscaffold.model.extension.adapter.git.run.check.exception import (
    SECheckRunInvalidAddress,
    SECheckRunInvalidName,
    SECheckRunInvalidRunAt,
    SECheckRunInvalidState,
)


class CheckRun(BaseModel):
    """One check judged by its latest run.

    Attributes:
        name (str): The name of the check.
        state (CheckState): The state of the latest run.
        address (Optional[str]): The address of the run, if known.
        run_at (Optional[datetime]): When the latest run happened, if known.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(description="The name of the check.")
    state: CheckState = Field(default=CheckState.PENDING, description="The state of the latest run.")
    address: Optional[str] = Field(default=None, description="The address of the run, if known.")
    run_at: Optional[datetime] = Field(default=None, description="When the latest run happened, if known.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a non-empty string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SECheckRunInvalidName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SECheckRunInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> CheckState:
        """Check that the state is a ``CheckState`` or its string value.

        Args:
            value (JsonValue): The raw state.

        Returns:
            CheckState: The state, or ``PENDING`` for ``None``.

        Raises:
            SECheckRunInvalidState: If the value is not a state.
        """
        if value is None:
            return CheckState.PENDING
        if isinstance(value, CheckState):
            return value
        if isinstance(value, str) and value in {state.value for state in CheckState}:
            return CheckState(value)
        raise SECheckRunInvalidState(
            f"Invalid state: {value!r}.",
            f"Must be one of {', '.join(state.value for state in CheckState)}.",
        )

    @field_validator("address", mode="before")
    def validate_address(cls, value: JsonValue) -> Optional[str]:
        """Check that the address is absent or a non-empty string.

        Args:
            value (JsonValue): The raw address.

        Returns:
            Optional[str]: The stripped address, or ``None``.

        Raises:
            SECheckRunInvalidAddress: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SECheckRunInvalidAddress(
                f"Invalid address: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("run_at", mode="before")
    def validate_run_at(cls, value: JsonValue) -> Optional[datetime]:
        """Check that the run time is absent, a datetime or an ISO 8601 string.

        Args:
            value (JsonValue): The raw run time.

        Returns:
            Optional[datetime]: The run time, or ``None``.

        Raises:
            SECheckRunInvalidRunAt: If the value is not a datetime or an ISO 8601 string.
        """
        if value is None:
            return None
        if isinstance(value, datetime):
            return value
        if isinstance(value, str):
            try:
                return datetime.fromisoformat(value)
            except ValueError as error:
                raise SECheckRunInvalidRunAt(
                    f"Invalid run_at: {value!r}.",
                    "Must be an ISO 8601 date and time.",
                ) from error
        raise SECheckRunInvalidRunAt(
            f"Invalid run_at: {value!r}.",
            "Must be an ISO 8601 date and time.",
        )

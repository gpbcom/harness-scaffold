from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.git.enums import CheckState
from hscaffold.model.extension.adapter.git.run.workflow.exception import (
    SEWorkflowRunInvalidAddress,
    SEWorkflowRunInvalidId,
    SEWorkflowRunInvalidState,
    SEWorkflowRunInvalidWorkflow,
)


class WorkflowRun(BaseModel):
    """The reference to one run of a workflow, as started and followed on a Git host.

    Attributes:
        id (str): The identifier of the run on the host.
        workflow (str): The workflow the run belongs to.
        state (CheckState): The state of the run.
        address (Optional[str]): The address of the run, if known.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(description="The identifier of the run on the host.")
    workflow: str = Field(description="The workflow the run belongs to.")
    state: CheckState = Field(default=CheckState.PENDING, description="The state of the run.")
    address: Optional[str] = Field(default=None, description="The address of the run, if known.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that the identifier is a non-empty string.

        Args:
            value (JsonValue): The raw identifier.

        Returns:
            str: The stripped identifier.

        Raises:
            SEWorkflowRunInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEWorkflowRunInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("workflow", mode="before")
    def validate_workflow(cls, value: JsonValue) -> str:
        """Check that the workflow is a non-empty string.

        Args:
            value (JsonValue): The raw workflow.

        Returns:
            str: The stripped workflow.

        Raises:
            SEWorkflowRunInvalidWorkflow: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEWorkflowRunInvalidWorkflow(
                f"Invalid workflow: {value!r}.",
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
            SEWorkflowRunInvalidState: If the value is not a state.
        """
        if value is None:
            return CheckState.PENDING
        if isinstance(value, CheckState):
            return value
        if isinstance(value, str) and value in {state.value for state in CheckState}:
            return CheckState(value)
        raise SEWorkflowRunInvalidState(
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
            SEWorkflowRunInvalidAddress: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEWorkflowRunInvalidAddress(
                f"Invalid address: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

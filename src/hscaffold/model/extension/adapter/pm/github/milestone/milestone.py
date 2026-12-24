from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.milestone.enums import MilestoneState
from hscaffold.model.extension.adapter.pm.github.milestone.exception import (
    SEMilestoneResourceInvalidNodeId,
    SEMilestoneResourceInvalidNumber,
    SEMilestoneResourceInvalidState,
    SEMilestoneResourceInvalidTitle,
)
from hscaffold.model.extension.adapter.pm.model import PmModel


class MilestoneResource(PmModel):
    """A milestone as GitHub's REST API gives it, holding only the keys the adapter reads.

    Attributes:
        number (int): The number of the milestone in its repository.
        title (str): The title of the milestone.
        state (MilestoneState): Whether the milestone is open or closed.
        node_id (str): The GraphQL id of the milestone.

    Notes:
        - It answers ``GET``, ``POST`` and ``PATCH`` of ``/repos/{owner}/{repo}/milestones``.
        - The keys are read by their names, GitHub's own snake_case keys, and written in kebab-case by ``PmModel``.
        - The transport builds it with ``MilestoneResource.model_validate(value, extra="ignore")``, as GitHub's REST
          answer carries some twenty keys the adapter never reads and gains new ones. The model itself forbids extra
          keys (``PmModel``), so a model built in the code keeps the rule. This is the same choice as the GitLab
          transport's.
    """

    number: int = Field(description="The number of the milestone in its repository.")
    title: str = Field(description="The title of the milestone.")
    state: MilestoneState = Field(description="Whether the milestone is open or closed.")
    node_id: str = Field(description="The GraphQL id of the milestone.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("number", mode="before")
    def validate_number(cls, value: JsonValue) -> int:
        """Check that the number is an integer of 1 or more.

        Args:
            value (JsonValue): The raw number.

        Returns:
            int: The number.

        Raises:
            SEMilestoneResourceInvalidNumber: If the value is not an integer of 1 or more.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise SEMilestoneResourceInvalidNumber(
                f"Invalid number: {value!r}.",
                "Must be an integer of 1 or more.",
            )
        return value

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that the title is a non-empty string.

        Args:
            value (JsonValue): The raw title.

        Returns:
            str: The stripped title.

        Raises:
            SEMilestoneResourceInvalidTitle: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEMilestoneResourceInvalidTitle(
                f"Invalid title: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> MilestoneState:
        """Check that the state is one of the milestone states.

        Args:
            value (JsonValue): The raw state.

        Returns:
            MilestoneState: The state.

        Raises:
            SEMilestoneResourceInvalidState: If the value is not ``open`` or ``closed``.
        """
        if not isinstance(value, str) or value not in [state.value for state in MilestoneState]:
            raise SEMilestoneResourceInvalidState(
                f"Invalid state: {value!r}.",
                "Must be open or closed.",
            )
        return MilestoneState(value)

    @field_validator("node_id", mode="before")
    def validate_node_id(cls, value: JsonValue) -> str:
        """Check that the node id is a non-empty string.

        Args:
            value (JsonValue): The raw node id.

        Returns:
            str: The stripped node id.

        Raises:
            SEMilestoneResourceInvalidNodeId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEMilestoneResourceInvalidNodeId(
                f"Invalid node id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

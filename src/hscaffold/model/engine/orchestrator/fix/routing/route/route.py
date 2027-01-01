from __future__ import annotations

# Standard library imports
from typing import List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.fix.blocker.blocker import FixBlocker
from hscaffold.model.engine.orchestrator.fix.routing.route.exception import (
    SEFixRouteInvalidBlockers,
    SEFixRouteInvalidTaskId,
)


class FixRoute(BaseModel):
    """The blockers of one task, where a routing would otherwise hold a dictionary (D66).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        task_id (str): The identifier of the task.
        blockers (List[FixBlocker]): The blockers of the task, in their order.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    task_id: str = Field(description="The identifier of the task.")
    blockers: List[FixBlocker] = Field(default=[], description="The blockers of the task, in their order.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("task_id", mode="before")
    def validate_task_id(cls, value: JsonValue) -> str:
        """Check that ``task_id`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped identifier.

        Raises:
            SEFixRouteInvalidTaskId: If the value is no string or is empty once stripped.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEFixRouteInvalidTaskId(f"Invalid task_id: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("blockers", mode="before")
    def validate_blockers(cls, value: Union[JsonValue, List[FixBlocker]]) -> List[FixBlocker]:
        """Check that ``blockers`` is a list of blockers or of their mappings.

        Args:
            value (Union[JsonValue, List[FixBlocker]]): The raw input.

        Returns:
            List[FixBlocker]: The blockers, in their order, ``[]`` for ``None``.

        Raises:
            SEFixRouteInvalidBlockers: If the value is no list of valid blockers.
        """
        if value is None:
            return []
        message = "Must be a list of blockers."
        if not isinstance(value, list):
            raise SEFixRouteInvalidBlockers(f"Invalid blockers: {value!r}.", message)
        try:
            return [FixBlocker.model_validate(item) for item in value]
        except (SEInvalidModelException, ValidationError) as error:
            raise SEFixRouteInvalidBlockers(f"Invalid blockers: {value!r}.", message) from error

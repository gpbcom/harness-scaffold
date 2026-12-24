from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.lifecycle.workflow.change.change import PackChange
from hscaffold.model.module.lifecycle.workflow.plan.exception import (
    SEWorkflowUpdatePlanDuplicateChange,
    SEWorkflowUpdatePlanInvalidChanges,
    SEWorkflowUpdatePlanInvalidRefusals,
)
from hscaffold.model.module.lifecycle.workflow.refusal.refusal import PackRefusal


class WorkflowUpdatePlan(BaseModel):
    """What an update of the workflow packs offers and refuses.

    Attributes:
        changes (List[PackChange]): The updates offered, at most one for each pack.
        refusals (List[PackRefusal]): The updates refused.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, arbitrary_types_allowed=True)

    changes: List[PackChange] = Field(default_factory=list, description="The updates offered, at most one a pack.")
    refusals: List[PackRefusal] = Field(default_factory=list, description="The updates refused.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def idle(self) -> bool:
        """Tell whether there is no update to apply.

        Returns:
            bool: ``True`` when no change is offered.
        """
        return not self.changes

    @field_validator("changes", mode="before")
    def validate_changes(cls, value: JsonValue) -> List[PackChange]:
        """Check that ``changes`` is a list of changes, no two of them of the same pack.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[PackChange]: The changes, empty for ``None``.

        Raises:
            SEWorkflowUpdatePlanInvalidChanges: If the value is no list of changes or mappings.
            SEWorkflowUpdatePlanDuplicateChange: If two changes are of the same kind and name.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, (PackChange, dict)) for item in value):
            raise SEWorkflowUpdatePlanInvalidChanges(f"Invalid changes: {value!r}.", "Must be a list of pack changes.")
        changes = [item if isinstance(item, PackChange) else PackChange.model_validate(item) for item in value]
        packs = [(change.preview.pin.kind, change.preview.pin.name) for change in changes]
        if len(set(packs)) != len(packs):
            raise SEWorkflowUpdatePlanDuplicateChange(
                f"Invalid changes: {value!r}.", "Must be at most one change for each kind and name of pack."
            )
        return changes

    @field_validator("refusals", mode="before")
    def validate_refusals(cls, value: JsonValue) -> List[PackRefusal]:
        """Check that ``refusals`` is a list of refusals.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[PackRefusal]: The refusals, empty for ``None``.

        Raises:
            SEWorkflowUpdatePlanInvalidRefusals: If the value is no list of refusals or mappings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, (PackRefusal, dict)) for item in value):
            raise SEWorkflowUpdatePlanInvalidRefusals(
                f"Invalid refusals: {value!r}.", "Must be a list of pack refusals."
            )
        return [item if isinstance(item, PackRefusal) else PackRefusal.model_validate(item) for item in value]

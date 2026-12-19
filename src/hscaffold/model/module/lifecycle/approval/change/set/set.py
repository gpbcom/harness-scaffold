from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.lifecycle.approval.change.change import RequiredChange
from hscaffold.model.module.lifecycle.approval.change.set.exception import (
    SERequiredChangeSetDuplicatePath,
    SERequiredChangeSetInvalidChanges,
)


class RequiredChangeSet(BaseModel):
    """The changes a project's requirements call for, shown and approved as one.

    Attributes:
        changes (List[RequiredChange]): At least one change, in the order given.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    changes: List[RequiredChange] = Field(description="At least one change, in the order given.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("changes", mode="before")
    def validate_changes(cls, value: JsonValue) -> JsonValue:
        """Check that ``changes`` is a non-empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, for Pydantic to build.

        Raises:
            SERequiredChangeSetInvalidChanges: If the value is no list or is empty.
        """
        if not isinstance(value, list) or not value:
            raise SERequiredChangeSetInvalidChanges(f"Invalid changes: {value!r}.", "Must be a non-empty list.")
        return value

    @model_validator(mode="after")
    def validate_paths(self) -> RequiredChangeSet:  # noqa: N804
        """Check that no two changes write the same path.

        Returns:
            RequiredChangeSet: The set itself.

        Raises:
            SERequiredChangeSetDuplicatePath: If two changes have the same ``file.path``.
        """
        seen: List[str] = []
        for change in self.changes:
            if change.file.path in seen:
                raise SERequiredChangeSetDuplicatePath(
                    f"Invalid changes: {change.file.path!r} appears twice.", "Must write each path once."
                )
            seen.append(change.file.path)
        return self

    @property
    def paths(self) -> List[str]:
        """Give the file paths of the changes, sorted.

        Returns:
            List[str]: The sorted paths.
        """
        return sorted(change.file.path for change in self.changes)

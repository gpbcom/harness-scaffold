from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.engine.orchestrator.run.progress.partner.exception import (
    SETaskPartnersInvalidPartners,
    SETaskPartnersInvalidTaskId,
    SETaskPartnersSelfPartner,
)


class TaskPartners(BaseModel):
    """The tasks one task is deadlocked with.

    Attributes:
        task_id (str): The identifier of the task.
        partners (List[str]): The other tasks of its cycles, sorted and unique.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    task_id: str = Field(description="The identifier of the task.")
    partners: List[str] = Field(description="The other tasks of its cycles, sorted and unique.")

    @field_validator("task_id", mode="before")
    def validate_task_id(cls, value: JsonValue) -> str:
        """Check that the task id is a non-empty string.

        Args:
            value (JsonValue): The raw task id.

        Returns:
            str: The stripped task id.

        Raises:
            SETaskPartnersInvalidTaskId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SETaskPartnersInvalidTaskId(
                f"Invalid task_id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("partners", mode="before")
    def validate_partners(cls, value: JsonValue) -> List[str]:
        """Check that the partners are a non-empty list of sorted, unique, non-empty strings.

        Args:
            value (JsonValue): The raw partners.

        Returns:
            List[str]: The stripped partners.

        Raises:
            SETaskPartnersInvalidPartners: If the value is not such a list.
        """
        if isinstance(value, list) and value and all(isinstance(item, str) and item.strip() for item in value):
            partners = [str(item).strip() for item in value]
            if partners == sorted(set(partners)):
                return partners
        raise SETaskPartnersInvalidPartners(
            f"Invalid partners: {value!r}.",
            "Must be a non-empty list of sorted, unique, non-empty strings.",
        )

    @model_validator(mode="after")
    def validate_self_partner(self) -> TaskPartners:  # noqa: N804
        """Check that the task is not one of its own partners.

        Returns:
            TaskPartners: The checked model.

        Raises:
            SETaskPartnersSelfPartner: If the partners hold the task id.
        """
        if self.task_id in self.partners:
            raise SETaskPartnersSelfPartner(
                f"Invalid partners: {self.partners!r}.",
                f"Must not hold the task itself, {self.task_id}.",
            )
        return self

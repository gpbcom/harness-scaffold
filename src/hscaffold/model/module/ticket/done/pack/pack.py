from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.done.pack.exception import (
    SEDonePackInvalidPack,
    SEDonePackInvalidSteps,
    SEDonePackStepMismatch,
)
from hscaffold.model.module.ticket.done.step.step import DoneStep


class DonePack(BaseModel):
    """The done steps one language pack runs on a ticket (UC-F5-05).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        pack (str): The id of the language pack.
        steps (List[DoneStep]): The steps of the pack, empty when no path calls for a check.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    pack: str = Field(description="The id of the language pack.")
    steps: List[DoneStep] = Field(default=[], description="The steps of the pack.")

    @field_validator("pack", mode="before")
    def validate_pack(cls, value: JsonValue) -> str:
        """Check that the pack is a non-empty string.

        Args:
            value (JsonValue): The raw pack id.

        Returns:
            str: The stripped pack id.

        Raises:
            SEDonePackInvalidPack: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEDonePackInvalidPack(
                f"Invalid pack: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("steps", mode="before")
    def validate_steps(cls, value: JsonValue) -> List[DoneStep]:
        """Check that ``steps`` is a list of steps, and turn ``None`` into ``[]``.

        Args:
            value (JsonValue): The raw input, each item a ``DoneStep`` or a dictionary that is one.

        Returns:
            List[DoneStep]: The steps.

        Raises:
            SEDonePackInvalidSteps: If the value is no list of steps.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEDonePackInvalidSteps(
                f"Invalid steps: {value!r}.",
                "Must be a list of done steps.",
            )
        steps: List[DoneStep] = []
        for position, item in enumerate(value, start=1):
            if isinstance(item, DoneStep):
                steps.append(item)
                continue
            if not isinstance(item, dict):
                raise SEDonePackInvalidSteps(
                    f"Invalid steps: item {position} is {item!r}.",
                    "Each step must be a dictionary of the step's keys.",
                )
            try:
                steps.append(DoneStep.model_validate(item))
            except ValidationError as error:
                raise SEDonePackInvalidSteps(
                    f"Invalid steps: item {position} is refused.",
                    "Fix that step's fields.",
                ) from error
            except SEInvalidModelException as error:
                raise SEDonePackInvalidSteps(
                    f"Invalid steps: item {position} is refused. {error.cause}",
                    "Fix that step's field.",
                ) from error
        return steps

    @model_validator(mode="after")
    def validate_step_packs(self) -> DonePack:  # noqa: N804
        """Check that every step belongs to the pack.

        Returns:
            DonePack: The model itself.

        Raises:
            SEDonePackStepMismatch: If a step names another pack.
        """
        others = sorted({step.pack for step in self.steps if step.pack != self.pack})
        if others:
            raise SEDonePackStepMismatch(
                f"Invalid steps: they name {', '.join(others)}.",
                f"Every step must belong to the pack {self.pack}.",
            )
        return self

from __future__ import annotations

# Standard library imports
from typing import List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.model.core.entry.value.exception import SEInvalidJsonEntryException
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.module.adoption.ticket.task.exception import SECarriedTaskInvalidEntries


class CarriedTask(BaseModel):
    """One task object of the other harness's plan, kept whole and in its order.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        entries (List[JsonEntry]): The keys and values of the task object, in their order, as a list and never a
            dictionary (D66).
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    entries: List[JsonEntry] = Field(
        default_factory=list, description="The keys and values of the task object, in their order."
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("entries", mode="before")
    def validate_entries(cls, value: Union[JsonValue, List[JsonEntry]]) -> List[JsonEntry]:
        """Read ``entries`` from a list of entries with distinct keys, and turn ``None`` into ``[]``.

        Args:
            value (Union[JsonValue, List[JsonEntry]]): The raw input.

        Returns:
            List[JsonEntry]: The entries, in their order.

        Raises:
            SECarriedTaskInvalidEntries: If the value is no list of entries, or two entries share a key.
        """
        if value is None:
            return []
        refusal = SECarriedTaskInvalidEntries(
            f"Invalid entries: {value!r}.",  # noqa: E501
            "Must be a list of entries with distinct keys.",
        )
        if not isinstance(value, list):
            raise refusal
        try:
            entries = [JsonEntry.model_validate(item) for item in value]
        except (SEInvalidJsonEntryException, ValidationError) as error:
            raise refusal from error
        if len({entry.key for entry in entries}) != len(entries):
            raise refusal
        return entries

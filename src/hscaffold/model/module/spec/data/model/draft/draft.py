from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.spec.data.model.draft.exception import (
    SEDataModelDraftDuplicateEntity,
    SEDataModelDraftInvalidEntities,
)
from hscaffold.model.module.spec.data.model.entity.entity import DataEntity


class DataModelDraft(BaseModel):
    """The data model drafted from the personas and entities.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        entities (List[DataEntity]): The entities of the draft.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    entities: List[DataEntity] = Field(default=[], description="The entities of the draft.")

    @field_validator("entities", mode="before")
    def validate_entities(cls, value: JsonValue) -> JsonValue:
        """Check that ``entities`` is a list, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, unchanged, or an empty list.

        Raises:
            SEDataModelDraftInvalidEntities: If the value is no list.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEDataModelDraftInvalidEntities(f"Invalid entities: {value!r}.", "Must be a list.")
        return value

    @model_validator(mode="after")
    def validate_unique_entities(self) -> DataModelDraft:  # noqa: N804
        """Check that no two entities share one name, ignoring case.

        Returns:
            DataModelDraft: The draft, unchanged.

        Raises:
            SEDataModelDraftDuplicateEntity: If two entities have names equal ignoring case.
        """
        seen = set()
        for item in self.entities:
            key = item.name.casefold()
            if key in seen:
                raise SEDataModelDraftDuplicateEntity(
                    f"Invalid entities[].name: {item.name!r} is listed twice.", "Must list each entity once."
                )
            seen.add(key)
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def entity(self, name: str) -> Optional[DataEntity]:
        """Find one entity.

        Args:
            name (str): The name to look for, ignoring case.

        Returns:
            Optional[DataEntity]: The entity whose name equals ``name`` ignoring case, or ``None``.
        """
        for item in self.entities:
            if item.name.casefold() == name.casefold():
                return item
        return None

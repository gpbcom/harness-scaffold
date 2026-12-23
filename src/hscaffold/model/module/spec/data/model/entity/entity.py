from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.spec.data.model.entity.exception import (
    SEDataEntityDuplicateField,
    SEDataEntityInvalidFields,
    SEDataEntityInvalidInvariants,
    SEDataEntityInvalidKnown,
    SEDataEntityInvalidName,
    SEDataEntityInvalidQuestions,
    SEDataEntityInvalidRelations,
    SEDataEntityInvalidStates,
)
from hscaffold.model.module.spec.data.model.field.field import DataField
from hscaffold.model.module.spec.data.model.relation.relation import DataRelation


class DataEntity(BaseModel):
    """One entity of the drafted data model.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        name (str): The name of the entity.
        fields (List[DataField]): The fields of the entity.
        relations (List[DataRelation]): The relations to other entities.
        states (List[str]): The states the entity goes through.
        invariants (List[str]): The rules that always hold.
        questions (List[str]): The questions still open.
        known (bool): ``False`` for an entity the record does not name, a proposal to add.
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

    name: str = Field(description="The name of the entity.")
    fields: List[DataField] = Field(default=[], description="The fields of the entity.")
    relations: List[DataRelation] = Field(default=[], description="The relations to other entities.")
    states: List[str] = Field(default=[], description="The states the entity goes through.")
    invariants: List[str] = Field(default=[], description="The rules that always hold.")
    questions: List[str] = Field(default=[], description="The questions still open.")
    known: bool = Field(default=True, description="False for an entity the record does not name, a proposal to add.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEDataEntityInvalidName: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEDataEntityInvalidName(f"Invalid name: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("fields", mode="before")
    def validate_fields(cls, value: JsonValue) -> JsonValue:
        """Check that ``fields`` is a list, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, unchanged, or an empty list.

        Raises:
            SEDataEntityInvalidFields: If the value is no list.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEDataEntityInvalidFields(f"Invalid fields: {value!r}.", "Must be a list.")
        return value

    @field_validator("relations", mode="before")
    def validate_relations(cls, value: JsonValue) -> JsonValue:
        """Check that ``relations`` is a list, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, unchanged, or an empty list.

        Raises:
            SEDataEntityInvalidRelations: If the value is no list.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEDataEntityInvalidRelations(f"Invalid relations: {value!r}.", "Must be a list.")
        return value

    @field_validator("states", mode="before")
    def validate_states(cls, value: JsonValue) -> List[str]:
        """Check that ``states`` is a list of non-empty strings, strip them, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped items.

        Raises:
            SEDataEntityInvalidStates: If the value is no list or an item is no string or is empty.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEDataEntityInvalidStates(f"Invalid states: {value!r}.", "Must be a list of non-empty strings.")
        items = [item.strip() if isinstance(item, str) else "" for item in value]
        if not all(items):
            raise SEDataEntityInvalidStates(f"Invalid states: {value!r}.", "Must be a list of non-empty strings.")
        return items

    @field_validator("invariants", mode="before")
    def validate_invariants(cls, value: JsonValue) -> List[str]:
        """Check that ``invariants`` is a list of non-empty strings, strip them, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped items.

        Raises:
            SEDataEntityInvalidInvariants: If the value is no list or an item is no string or is empty.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEDataEntityInvalidInvariants(
                f"Invalid invariants: {value!r}.", "Must be a list of non-empty strings."
            )
        items = [item.strip() if isinstance(item, str) else "" for item in value]
        if not all(items):
            raise SEDataEntityInvalidInvariants(
                f"Invalid invariants: {value!r}.", "Must be a list of non-empty strings."
            )
        return items

    @field_validator("questions", mode="before")
    def validate_questions(cls, value: JsonValue) -> List[str]:
        """Check that ``questions`` is a list of non-empty strings, strip them, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped items.

        Raises:
            SEDataEntityInvalidQuestions: If the value is no list or an item is no string or is empty.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEDataEntityInvalidQuestions(f"Invalid questions: {value!r}.", "Must be a list of non-empty strings.")
        items = [item.strip() if isinstance(item, str) else "" for item in value]
        if not all(items):
            raise SEDataEntityInvalidQuestions(f"Invalid questions: {value!r}.", "Must be a list of non-empty strings.")
        return items

    @field_validator("known", mode="before")
    def validate_known(cls, value: JsonValue) -> bool:
        """Check that ``known`` is a bool, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEDataEntityInvalidKnown: If the value is no bool.
        """
        if value is None:
            return True
        if not isinstance(value, bool):
            raise SEDataEntityInvalidKnown(f"Invalid known: {value!r}.", "Must be a bool.")
        return value

    @model_validator(mode="after")
    def validate_unique_fields(self) -> DataEntity:  # noqa: N804
        """Check that no two fields share one name, ignoring case.

        Returns:
            DataEntity: The entity, unchanged.

        Raises:
            SEDataEntityDuplicateField: If two fields have names equal ignoring case.
        """
        seen = set()
        for item in self.fields:
            key = item.name.casefold()
            if key in seen:
                raise SEDataEntityDuplicateField(
                    f"Invalid fields[].name: {item.name!r} is listed twice.", "Must list each field once."
                )
            seen.add(key)
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def field(self, name: str) -> Optional[DataField]:
        """Find one field.

        Args:
            name (str): The name to look for, ignoring case.

        Returns:
            Optional[DataField]: The field whose name equals ``name`` ignoring case, or ``None``.
        """
        for item in self.fields:
            if item.name.casefold() == name.casefold():
                return item
        return None

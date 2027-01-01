from __future__ import annotations

# Standard library imports
from typing import Dict, List, Mapping

# Third-party imports
from pydantic import Field, JsonValue, SerializerFunctionWrapHandler, field_validator, model_serializer, model_validator

# First-party imports
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.persona.answer.exception import (
    SEPersonaRecordInvalidUnknownKeys,
    SEPersonaRecordInvalidValue,
)


class PersonaRecord(QaModel):
    """One persona record as the agent drew it, not yet judged by the persona contract.

    Attributes:
        id (JsonValue): The raw slug of the persona.
        spec_name (JsonValue): The raw name of the persona in the specifications.
        spec_refs (JsonValue): The raw IDs of the specifications the persona comes from.
        kind (JsonValue): The raw kind of the persona.
        surfaces (JsonValue): The raw surfaces the persona uses.
        skill (JsonValue): The raw skill of the persona.
        language (JsonValue): The raw language tag of the persona.
        device (JsonValue): The raw device of the persona.
        vocabulary (JsonValue): The raw words the persona uses.
        never_does (JsonValue): The raw list of what the persona never does.
        habits (JsonValue): The raw habits of the persona.
        priority (JsonValue): The raw priority in the rollout.
        status (JsonValue): The raw status of the persona.
        unknown_keys (List[str]): The keys of the record that the contract does not read.

    Notes:
        - The values are judged later by ``PersonaRoster``, so that one bad record is refused on its own.
        - A key the contract does not read is kept by its name only, so that the roster refuses its record.
        - The record is dumped as it was given: only its given keys, each unknown one with ``None``.
    """

    id: JsonValue = Field(default=None, description="The raw slug of the persona.")
    spec_name: JsonValue = Field(default=None, description="The raw name of the persona in the specifications.")
    spec_refs: JsonValue = Field(default=None, description="The raw IDs of the specifications of the persona.")
    kind: JsonValue = Field(default=None, description="The raw kind of the persona.")
    surfaces: JsonValue = Field(default=None, description="The raw surfaces the persona uses.")
    skill: JsonValue = Field(default=None, description="The raw skill of the persona.")
    language: JsonValue = Field(default=None, description="The raw language tag of the persona.")
    device: JsonValue = Field(default=None, description="The raw device of the persona.")
    vocabulary: JsonValue = Field(default=None, description="The raw words the persona uses.")
    never_does: JsonValue = Field(default=None, description="The raw list of what the persona never does.")
    habits: JsonValue = Field(default=None, description="The raw habits of the persona.")
    priority: JsonValue = Field(default=None, description="The raw priority in the rollout.")
    status: JsonValue = Field(default=None, description="The raw status of the persona.")
    unknown_keys: List[str] = Field(default_factory=list, description="The keys the contract does not read.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @model_validator(mode="before")
    def validate_keys(cls, value: JsonValue) -> JsonValue:
        """Set aside the names of the keys the contract does not read.

        Args:
            value (JsonValue): The raw record.

        Returns:
            JsonValue: The record with its read keys and ``unknown_keys``, or the value when it is no mapping.
        """
        if not isinstance(value, Mapping):
            return value
        names = [name for name in cls.model_fields if name != "unknown_keys"]
        spellings = {name.replace("_", "-"): name.replace("_", "-") for name in names}
        spellings.update({name: name.replace("_", "-") for name in names})
        read: Dict[str, JsonValue] = {}
        unknown: List[JsonValue] = []
        for key, item in value.items():
            alias = spellings.get(key)
            if alias is None or (key != alias and alias in value):
                unknown.append(key)
            else:
                read[key] = item
        if unknown:
            read["unknown_keys"] = unknown
        return read

    @field_validator(
        "id",
        "spec_name",
        "spec_refs",
        "kind",
        "surfaces",
        "skill",
        "language",
        "device",
        "vocabulary",
        "never_does",
        "habits",
        "priority",
        "status",
        mode="before",
    )
    def validate_values(cls, value: JsonValue) -> JsonValue:
        """Check that a value is of a JSON type, leaving its judgement to the persona contract.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The value, unchanged.

        Raises:
            SEPersonaRecordInvalidValue: If the value is of no JSON type.
        """
        if value is not None and not isinstance(value, (bool, int, float, str, list, dict)):
            raise SEPersonaRecordInvalidValue(f"Invalid value: {value!r}.", "Must be a JSON value.")
        return value

    @field_validator("unknown_keys", mode="before")
    def validate_unknown_keys(cls, value: JsonValue) -> List[str]:
        """Check that ``unknown_keys`` is a list of strings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The names of the keys.

        Raises:
            SEPersonaRecordInvalidUnknownKeys: If the value is not a list of strings.
        """
        if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
            raise SEPersonaRecordInvalidUnknownKeys(f"Invalid unknown-keys: {value!r}.", "Must be a list of strings.")
        return [item for item in value if isinstance(item, str)]

    @model_serializer(mode="wrap")
    def serialize_record(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]:
        """Dump the record with the keys it was given.

        Args:
            handler (``SerializerFunctionWrapHandler``): The default serialiser of the model.

        Returns:
            Dict[str, JsonValue]: The given keys in kebab-case, each unknown key with ``None``.
        """
        given = {name.replace("_", "-") for name in self.model_fields_set if name != "unknown_keys"}
        read = {key: item for key, item in handler(self).items() if key in given}
        return {**read, **dict.fromkeys(self.unknown_keys)}

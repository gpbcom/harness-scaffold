from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Type, Union

# Third-party imports
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    ValidationError,
    ValidationInfo,
    field_serializer,
    field_validator,
)

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.listing.listing import ListEntry
from hscaffold.model.module.spec.contradiction.vocabulary.exception import (
    SEContradictionVocabularyInvalidLimits,
    SEContradictionVocabularyInvalidModals,
    SEContradictionVocabularyInvalidUnits,
)


class ContradictionVocabulary(BaseModel):
    """The spellings the contradiction search recognises, by canonical key.

    Attributes:
        KEBAB_PATTERN (ClassVar[str]): The pattern of a kebab-case key.
        ERRORS (ClassVar[Dict[str, Type[SEInvalidModelException]]]): The exception of each field.
        units (List[ListEntry]): The spellings of each unit, by canonical key.
        limits (List[ListEntry]): The spellings of each limit, by canonical key.
        modals (List[ListEntry]): The spellings of each modal, by canonical key.
    """

    KEBAB_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"

    ERRORS: ClassVar[Dict[str, Type[SEInvalidModelException]]] = {
        "units": SEContradictionVocabularyInvalidUnits,
        "limits": SEContradictionVocabularyInvalidLimits,
        "modals": SEContradictionVocabularyInvalidModals,
    }

    model_config = ConfigDict(extra="forbid", frozen=True)

    units: List[ListEntry] = Field(description="The spellings of each unit, by canonical key.")
    limits: List[ListEntry] = Field(description="The spellings of each limit, by canonical key.")
    modals: List[ListEntry] = Field(description="The spellings of each modal, by canonical key.")

    ############################
    # Internal Helpers Methods #
    ############################

    def _written(self, entries: List[ListEntry]) -> Dict[str, List[str]]:
        """Write the entries of one field as a mapping.

        Args:
            entries (List[ListEntry]): The entries of the field.

        Returns:
            Dict[str, List[str]]: The spellings of each key, in the list's order.
        """
        return {entry.key: list(entry.values) for entry in entries}

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("units", "limits", "modals", mode="before")
    def validate_spellings(cls, value: Union[JsonValue, List[ListEntry]], info: ValidationInfo) -> List[ListEntry]:
        """Check that a field lists kebab-case keys with unique, non-empty spellings, and lower-case them.

        Args:
            value (Union[JsonValue, List[ListEntry]]): The raw input, a mapping or a list of entries.
            info (ValidationInfo): The field being validated.

        Returns:
            List[ListEntry]: The entries, their spellings stripped and lower-cased.

        Raises:
            SEContradictionVocabularyInvalidUnits: If ``units`` is invalid.
            SEContradictionVocabularyInvalidLimits: If ``limits`` is invalid.
            SEContradictionVocabularyInvalidModals: If ``modals`` is invalid.
        """
        field = str(info.field_name)
        exception = cls.ERRORS[field]
        if not isinstance(value, (dict, list)) or not value:
            raise exception(f"Invalid {field}: {value!r}.", "Must be a mapping with at least one entry.")
        items: List[Union[JsonValue, ListEntry]] = []
        if isinstance(value, dict):
            items.extend({"key": key, "values": spellings} for key, spellings in value.items())
        else:
            items.extend(value)
        seen: List[str] = []
        result: Dict[str, ListEntry] = {}
        for item in items:
            try:
                entry = ListEntry.model_validate(item)
            except (SEInvalidModelException, ValidationError) as error:
                raise exception(f"Invalid {field}: {item!r}.", "Must list spellings under a key.") from error
            if not re.fullmatch(cls.KEBAB_PATTERN, entry.key):
                raise exception(f"Invalid {field}: {entry.key!r}.", "Must have kebab-case keys.")
            if entry.key in result:
                raise exception(f"Invalid {field}: {entry.key!r}.", "Must not list a key twice.")
            if not entry.values:
                raise exception(f"Invalid {field}: {entry.key!r}.", "Must list at least one spelling under each key.")
            cleaned: List[str] = []
            for spelling in entry.values:
                text = spelling.strip().lower()
                if not text or "\r" in text or "\n" in text:
                    raise exception(f"Invalid {field}: {spelling!r}.", "Must have non-empty single-line spellings.")
                if text in seen:
                    raise exception(f"Invalid {field}: {spelling!r}.", "Must not list a spelling under two keys.")
                seen.append(text)
                cleaned.append(text)
            result[entry.key] = ListEntry(key=entry.key, values=cleaned)
        return list(result.values())

    @field_serializer("units")
    def serialize_units(self, units: List[ListEntry]) -> Dict[str, List[str]]:
        """Write ``units`` back as a mapping.

        Args:
            units (List[ListEntry]): The units.

        Returns:
            Dict[str, List[str]]: The spellings of each unit.
        """
        return self._written(units)

    @field_serializer("limits")
    def serialize_limits(self, limits: List[ListEntry]) -> Dict[str, List[str]]:
        """Write ``limits`` back as a mapping.

        Args:
            limits (List[ListEntry]): The limits.

        Returns:
            Dict[str, List[str]]: The spellings of each limit.
        """
        return self._written(limits)

    @field_serializer("modals")
    def serialize_modals(self, modals: List[ListEntry]) -> Dict[str, List[str]]:
        """Write ``modals`` back as a mapping.

        Args:
            modals (List[ListEntry]): The modals.

        Returns:
            Dict[str, List[str]]: The spellings of each modal.
        """
        return self._written(modals)

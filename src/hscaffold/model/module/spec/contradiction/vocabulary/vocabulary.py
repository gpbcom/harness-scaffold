from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Type

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationInfo, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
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
        units (Dict[str, List[str]]): The spellings of each unit.
        limits (Dict[str, List[str]]): The spellings of each limit.
        modals (Dict[str, List[str]]): The spellings of each modal.
    """

    KEBAB_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"

    ERRORS: ClassVar[Dict[str, Type[SEInvalidModelException]]] = {
        "units": SEContradictionVocabularyInvalidUnits,
        "limits": SEContradictionVocabularyInvalidLimits,
        "modals": SEContradictionVocabularyInvalidModals,
    }

    model_config = ConfigDict(extra="forbid", frozen=True)

    units: Dict[str, List[str]] = Field(description="The spellings of each unit, by canonical key.")
    limits: Dict[str, List[str]] = Field(description="The spellings of each limit, by canonical key.")
    modals: Dict[str, List[str]] = Field(description="The spellings of each modal, by canonical key.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("units", "limits", "modals", mode="before")
    def validate_spellings(cls, value: JsonValue, info: ValidationInfo) -> Dict[str, List[str]]:
        """Check that a field maps kebab-case keys to unique, non-empty spellings, and lower-case them.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): The field being validated.

        Returns:
            Dict[str, List[str]]: The mapping, its spellings stripped and lower-cased.

        Raises:
            SEContradictionVocabularyInvalidUnits: If ``units`` is invalid.
            SEContradictionVocabularyInvalidLimits: If ``limits`` is invalid.
            SEContradictionVocabularyInvalidModals: If ``modals`` is invalid.
        """
        field = str(info.field_name)
        exception = cls.ERRORS[field]
        if not isinstance(value, dict) or not value:
            raise exception(f"Invalid {field}: {value!r}.", "Must be a mapping with at least one entry.")
        seen: List[str] = []
        result: Dict[str, List[str]] = {}
        for key, spellings in value.items():
            if not re.fullmatch(cls.KEBAB_PATTERN, key):
                raise exception(f"Invalid {field}: {key!r}.", "Must have kebab-case keys.")
            if not isinstance(spellings, list) or not spellings:
                raise exception(f"Invalid {field}: {key!r}.", "Must list at least one spelling under each key.")
            cleaned: List[str] = []
            for spelling in spellings:
                text = spelling.strip().lower() if isinstance(spelling, str) else ""
                if not text or "\r" in text or "\n" in text:
                    raise exception(f"Invalid {field}: {spelling!r}.", "Must have non-empty single-line spellings.")
                if text in seen:
                    raise exception(f"Invalid {field}: {spelling!r}.", "Must not list a spelling under two keys.")
                seen.append(text)
                cleaned.append(text)
            result[key] = cleaned
        return result

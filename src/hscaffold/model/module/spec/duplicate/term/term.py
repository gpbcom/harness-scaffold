from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.duplicate.term.exception import SETermAliasesInvalidAliases, SETermAliasesInvalidTerm


class TermAliases(BaseModel):
    """The aliases of one glossary term, as name keys.

    Attributes:
        term (str): The name key of the term.
        aliases (List[str]): The name keys of its aliases, sorted and unique, empty when it has none.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    term: str = Field(description="The name key of the term.")
    aliases: List[str] = Field(default_factory=list, description="The name keys of its aliases, sorted and unique.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("term", mode="before")
    def validate_term(cls, value: JsonValue) -> str:
        """Check that ``term`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped key.

        Raises:
            SETermAliasesInvalidTerm: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SETermAliasesInvalidTerm(f"Invalid term: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("aliases", mode="before")
    def validate_aliases(cls, value: JsonValue) -> List[str]:
        """Check that ``aliases`` is a sorted list of distinct non-empty strings, ``None`` becoming empty.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped keys.

        Raises:
            SETermAliasesInvalidAliases: If the value is no list, is not sorted, repeats or holds an empty or
                non-string item.
        """
        if value is None:
            return []
        action = "Must be a sorted list of non-empty strings, with no repeat."
        if not isinstance(value, (list, tuple)):
            raise SETermAliasesInvalidAliases(f"Invalid aliases: {value!r}.", action)
        texts = [item.strip() if isinstance(item, str) else "" for item in value]
        if not all(texts) or texts != sorted(set(texts)):
            raise SETermAliasesInvalidAliases(f"Invalid aliases: {value!r}.", action)
        return texts

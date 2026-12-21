from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.spec.glossary.term.exception import (
    SEGlossaryTermInvalidAliases,
    SEGlossaryTermInvalidDefinition,
    SEGlossaryTermInvalidPages,
    SEGlossaryTermInvalidTerm,
)


class GlossaryTerm(BaseModel):
    """One term of the glossary of the specifications (E-F4-04).

    Attributes:
        term (str): The one word or phrase the specifications use for the thing.
        definition (str): What the term means, in one or two sentences.
        aliases (List[str]): The other words that mean the same thing.
        pages (List[str]): The ids of the pages that use the term, computed by a check.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    term: str = Field(description="The one word or phrase the specifications use for the thing.")
    definition: str = Field(description="What the term means, in one or two sentences.")
    aliases: List[str] = Field(default_factory=list, description="The other words that mean the same thing.")
    pages: List[str] = Field(default_factory=list, description="The ids of the pages that use the term.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("term", mode="before")
    def validate_term(cls, value: JsonValue) -> JsonValue:  # noqa: N805
        """Check that ``term`` is a non-empty one-line string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The stripped term.

        Raises:
            SEGlossaryTermInvalidTerm: If the value is no string, is empty or spans several lines.
        """
        if not isinstance(value, str) or not value.strip() or "\n" in value.strip() or "\r" in value.strip():
            raise SEGlossaryTermInvalidTerm(f"Invalid term: {value!r}.", "Must be a non-empty string on one line.")
        return value.strip()

    @field_validator("definition", mode="before")
    def validate_definition(cls, value: JsonValue) -> JsonValue:  # noqa: N805
        """Check that ``definition`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The stripped definition.

        Raises:
            SEGlossaryTermInvalidDefinition: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEGlossaryTermInvalidDefinition(f"Invalid definition: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("aliases", mode="before")
    def validate_aliases(cls, value: JsonValue) -> List[str]:  # noqa: N805
        """Check that every alias is a one-line string, none repeated ignoring case, and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped aliases, empty when the value is ``None``.

        Raises:
            SEGlossaryTermInvalidAliases: If the value is no list, an item is no string, is empty or spans several
                lines, or two items are equal ignoring case.
        """
        if value is None:
            return []
        items = [item.strip() for item in value if isinstance(item, str)] if isinstance(value, list) else []
        if (
            not isinstance(value, list)
            or len(items) != len(value)
            or any(not item or "\n" in item or "\r" in item for item in items)
            or len({item.lower() for item in items}) != len(items)
        ):
            raise SEGlossaryTermInvalidAliases(
                f"Invalid aliases: {value!r}.",
                "Must be a list of distinct non-empty strings on one line, ignoring case.",
            )
        return items

    @field_validator("pages", mode="before")
    def validate_pages(cls, value: JsonValue) -> List[str]:  # noqa: N805
        """Check that every page id is a non-empty string, none repeated, and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped page ids, empty when the value is ``None``.

        Raises:
            SEGlossaryTermInvalidPages: If the value is no list, an item is no string or is empty, or two items are
                equal.
        """
        if value is None:
            return []
        items = [item.strip() for item in value if isinstance(item, str)] if isinstance(value, list) else []
        if (
            not isinstance(value, list)
            or len(items) != len(value)
            or any(not item for item in items)
            or len(set(items)) != len(items)
        ):
            raise SEGlossaryTermInvalidPages(
                f"Invalid pages: {value!r}.",
                "Must be a list of distinct non-empty strings.",
            )
        return items

    @model_validator(mode="after")
    def validate_alias_differs(self) -> GlossaryTerm:  # noqa: N804
        """Check that no alias is the term itself, ignoring case.

        Returns:
            GlossaryTerm: This term.

        Raises:
            SEGlossaryTermInvalidAliases: If an alias equals the term ignoring case.
        """
        if self.term.lower() in {alias.lower() for alias in self.aliases}:
            raise SEGlossaryTermInvalidAliases(
                f"Invalid aliases: {self.aliases!r}.",
                "Must not hold the term itself, ignoring case.",
            )
        return self

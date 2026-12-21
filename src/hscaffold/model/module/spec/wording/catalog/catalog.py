from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationInfo, field_validator

# First-party imports
from hscaffold.model.module.spec.wording.catalog.exception import (
    SEWordingCatalogInvalidEmptyBodies,
    SEWordingCatalogInvalidKinds,
    SEWordingCatalogInvalidLength,
    SEWordingCatalogInvalidScenarioHeadings,
    SEWordingCatalogInvalidStatementHeading,
    SEWordingCatalogInvalidWords,
)


class WordingCatalog(BaseModel):
    """The ``spec-wording`` section of ``app.yaml``: the wording and measure checks (UC-F4-08, BR-F4-09).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        STATEMENT_LENGTH_WORDS_MIN (ClassVar[int]): The smallest number of words a statement may be limited to.
        KIND_PATTERN (ClassVar[str]): The shape of a kind code, lower-case letters only.
        requirement_kinds (List[str]): The kind codes whose pages are requirements.
        statement_heading (str): The level-two heading of a requirement's statement.
        scenario_headings (List[str]): The level-two headings that hold a requirement's scenario.
        empty_bodies (List[str]): The section bodies that count as empty.
        requirement_words (List[str]): The words a requirement must use.
        placeholders (List[str]): The words that must not be left in a page.
        vague_words (List[str]): The vague words and phrases.
        quality_words (List[str]): The quality words that need a measure and a target.
        statement_length_words (int): The most words one statement may hold.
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

    STATEMENT_LENGTH_WORDS_MIN: ClassVar[int] = 1
    KIND_PATTERN: ClassVar[str] = r"[a-z]+"

    requirement_kinds: List[str] = Field(description="The kind codes whose pages are requirements.")
    statement_heading: str = Field(description="The level-two heading of a requirement's statement.")
    scenario_headings: List[str] = Field(description="The level-two headings that hold a requirement's scenario.")
    empty_bodies: List[str] = Field(description="The section bodies that count as empty.")
    requirement_words: List[str] = Field(description="The words a requirement must use.")
    placeholders: List[str] = Field(description="The words that must not be left in a page.")
    vague_words: List[str] = Field(description="The vague words and phrases.")
    quality_words: List[str] = Field(description="The quality words that need a measure and a target.")
    statement_length_words: int = Field(description="The most words one statement may hold.")

    @field_validator("requirement_kinds", mode="before")
    def validate_requirement_kinds(cls, value: JsonValue) -> List[str]:
        """Check that ``requirement_kinds`` is a non-empty list of distinct kind codes.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped kinds, in the order given.

        Raises:
            SEWordingCatalogInvalidKinds: If the value is no such list.
        """
        if (
            not isinstance(value, list)
            or not value
            or any(not isinstance(item, str) for item in value)
            or any(not re.fullmatch(cls.KIND_PATTERN, str(item).strip()) for item in value)
            or len({str(item).strip() for item in value}) != len(value)
        ):
            raise SEWordingCatalogInvalidKinds(
                f"Invalid requirement-kinds: {value!r}.",
                "Must be a non-empty list of distinct kind codes made only of the letters a to z.",
            )
        return [str(item).strip() for item in value]

    @field_validator("statement_heading", mode="before")
    def validate_statement_heading(cls, value: JsonValue) -> str:
        """Check that ``statement_heading`` is a non-empty single line, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped heading.

        Raises:
            SEWordingCatalogInvalidStatementHeading: If the value is no such string.
        """
        if not isinstance(value, str) or not value.strip() or "\n" in value.strip() or "\r" in value.strip():
            raise SEWordingCatalogInvalidStatementHeading(
                f"Invalid statement-heading: {value!r}.",
                "Must be a non-empty string on a single line.",
            )
        return value.strip()

    @field_validator("scenario_headings", mode="before")
    def validate_scenario_headings(cls, value: JsonValue) -> List[str]:
        """Check that ``scenario_headings`` is a non-empty list of distinct single lines.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped headings, in the order given.

        Raises:
            SEWordingCatalogInvalidScenarioHeadings: If the value is no such list.
        """
        if (
            not isinstance(value, list)
            or not value
            or any(not isinstance(item, str) or not item.strip() or "\n" in item.strip() for item in value)
            or len({str(item).strip() for item in value}) != len(value)
        ):
            raise SEWordingCatalogInvalidScenarioHeadings(
                f"Invalid scenario-headings: {value!r}.",
                "Must be a non-empty list of distinct non-empty strings, each on a single line.",
            )
        return [str(item).strip() for item in value]

    @field_validator("empty_bodies", mode="before")
    def validate_empty_bodies(cls, value: JsonValue) -> List[str]:
        """Check that ``empty_bodies`` is a list of distinct single lines, possibly empty.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped bodies, in the order given.

        Raises:
            SEWordingCatalogInvalidEmptyBodies: If the value is no such list.
        """
        if (
            not isinstance(value, list)
            or any(not isinstance(item, str) or not item.strip() or "\n" in item.strip() for item in value)
            or len({str(item).strip() for item in value}) != len(value)
        ):
            raise SEWordingCatalogInvalidEmptyBodies(
                f"Invalid empty-bodies: {value!r}.",
                "Must be a list of distinct non-empty strings, each on a single line.",
            )
        return [str(item).strip() for item in value]

    @field_validator("requirement_words", "placeholders", "vague_words", "quality_words", mode="before")
    def validate_words(cls, value: JsonValue, info: ValidationInfo) -> List[str]:
        """Check that a word list holds distinct single lines, and that ``requirement_words`` is not empty.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): The field being validated.

        Returns:
            List[str]: The stripped words, in the order given.

        Raises:
            SEWordingCatalogInvalidWords: If the value is no such list.
        """
        name = str(info.field_name).replace("_", "-")
        if (
            not isinstance(value, list)
            or (name == "requirement-words" and not value)
            or any(not isinstance(item, str) or not item.strip() or "\n" in item.strip() for item in value)
            or len({str(item).strip().casefold() for item in value}) != len(value)
        ):
            raise SEWordingCatalogInvalidWords(
                f"Invalid {name}: {value!r}.",
                "Must be a list of distinct non-empty strings on a single line, with no word twice, "
                "ignoring case, and not empty for requirement-words.",
            )
        return [str(item).strip() for item in value]

    @field_validator("statement_length_words", mode="before")
    def validate_statement_length_words(cls, value: JsonValue) -> int:
        """Check that ``statement_length_words`` is an integer of at least the minimum.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The limit.

        Raises:
            SEWordingCatalogInvalidLength: If the value is no such integer.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.STATEMENT_LENGTH_WORDS_MIN:
            raise SEWordingCatalogInvalidLength(
                f"Invalid statement-length-words: {value!r}.",
                f"Must be an integer of at least {cls.STATEMENT_LENGTH_WORDS_MIN}.",
            )
        return value

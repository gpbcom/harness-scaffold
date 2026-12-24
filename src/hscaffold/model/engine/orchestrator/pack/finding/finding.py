from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.pack.finding.exception import (
    SEPackWordFindingInvalidLine,
    SEPackWordFindingInvalidPack,
    SEPackWordFindingInvalidWord,
)


class PackWordFinding(BaseModel):
    """A word of a provider, an AI coding tool or a model found in a pack (BR-F5-13).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        LINE_MIN (ClassVar[int]): The smallest ``line``.
        pack (str): The name of the pack the word is in.
        line (int): The line the word is on, counted from 1.
        word (str): The word found, in lower case.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    LINE_MIN: ClassVar[int] = 1

    pack: str = Field(description="The name of the pack the word is in.")
    line: int = Field(description="The line the word is on, counted from 1.")
    word: str = Field(description="The word found, in lower case.")

    @field_validator("pack", mode="before")
    def validate_pack(cls, value: JsonValue) -> str:
        """Check that the pack's name is a string that is not empty.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SEPackWordFindingInvalidPack: If the value is not valid.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPackWordFindingInvalidPack(f"Invalid pack: {value!r}.", "Must be a string that is not empty.")
        return value.strip()

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> int:
        """Check that the line is an integer of at least ``LINE_MIN``.

        Args:
            value (JsonValue): The raw line.

        Returns:
            int: The line.

        Raises:
            SEPackWordFindingInvalidLine: If the value is not valid.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SEPackWordFindingInvalidLine(
                f"Invalid line: {value!r}.", f"Must be an integer of at least {cls.LINE_MIN}."
            )
        return value

    @field_validator("word", mode="before")
    def validate_word(cls, value: JsonValue) -> str:
        """Check that the word is a string that is not empty.

        Args:
            value (JsonValue): The raw word.

        Returns:
            str: The stripped word, in lower case.

        Raises:
            SEPackWordFindingInvalidWord: If the value is not valid.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPackWordFindingInvalidWord(f"Invalid word: {value!r}.", "Must be a string that is not empty.")
        return value.strip().lower()

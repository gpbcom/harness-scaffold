from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.usage.line.exception import SECitedLineInvalidLine, SECitedLineInvalidSpecIds


class CitedLine(BaseModel):
    """The IDs one line of a specification page cites, in their order.

    Attributes:
        line (int): The number of the line, from 1.
        spec_ids (List[str]): The IDs the line cites, each once, in order of appearance.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    line: int = Field(description="The number of the line, from 1.")
    spec_ids: List[str] = Field(description="The IDs the line cites, each once, in order of appearance.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> int:
        """Check that ``line`` is an integer of at least 1.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The line.

        Raises:
            SECitedLineInvalidLine: If the value is no integer, is a boolean or is below 1.
        """
        if isinstance(value, int) and not isinstance(value, bool) and value >= 1:
            return value
        raise SECitedLineInvalidLine(f"Invalid line: {value!r}.", "Must be an integer of at least 1.")

    @field_validator("spec_ids", mode="before")
    def validate_spec_ids(cls, value: JsonValue) -> List[str]:
        """Check that ``spec_ids`` is a non-empty list of distinct non-empty strings and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped IDs, in their order.

        Raises:
            SECitedLineInvalidSpecIds: If the value is no list, is empty, repeats or holds an empty or non-string item.
        """
        items = value if isinstance(value, (list, tuple)) else []
        texts = [item.strip() if isinstance(item, str) else "" for item in items]
        if not texts or not all(texts) or len(set(texts)) != len(texts):
            raise SECitedLineInvalidSpecIds(
                f"Invalid spec_ids: {value!r}.", "Must be a non-empty list of IDs, with no repeat."
            )
        return texts

from __future__ import annotations

# Standard library imports
from typing import List, Set, Tuple

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.setup.interview.coverage.exception import (
    SECoverageDuplicateRow,
    SECoverageInvalidCheckedAgainst,
    SECoverageInvalidRows,
)
from hscaffold.model.module.setup.interview.coverage.row.row import CoverageRow
from hscaffold.model.module.setup.interview.model import InterviewModel


class Coverage(InterviewModel):
    """The technical coverage of SimpleERP: what each of its topics is covered by (BR-F11-02).

    Attributes:
        checked_against (str): What the coverage was last checked against, such as a date.
        rows (List[CoverageRow]): The rows, at least one.
    """

    checked_against: str = Field(description="What the coverage was last checked against.")
    rows: List[CoverageRow] = Field(description="The rows of the coverage.")

    @field_validator("checked_against", mode="before")
    def validate_checked_against(cls, value: JsonValue) -> str:
        """Check what the coverage was checked against.

        Args:
            value (JsonValue): The raw value.

        Returns:
            str: The stripped value.

        Raises:
            SECoverageInvalidCheckedAgainst: If it is not a text that is not empty.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SECoverageInvalidCheckedAgainst(
            f"Invalid checked-against: {value!r}.",
            "Must be a text that is not empty.",
        )

    @field_validator("rows", mode="before")
    def validate_rows(cls, value: JsonValue) -> JsonValue:
        """Check that the rows are a list of at least one.

        Args:
            value (JsonValue): The raw rows.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SECoverageInvalidRows: If it is not a list of at least one row.
        """
        if isinstance(value, list) and value:
            return value
        raise SECoverageInvalidRows(f"Invalid rows: {value!r}.", "Must be a list of at least one row.")

    @model_validator(mode="after")
    def validate_coverage(self) -> Coverage:  # noqa: N804
        """Check that no two rows share a topic and a source.

        Returns:
            Coverage: The model.

        Raises:
            SECoverageDuplicateRow: If two rows have the same topic and source.
        """
        seen: Set[Tuple[str, str]] = set()
        for row in self.rows:
            key = (row.topic, row.source)
            if key in seen:
                raise SECoverageDuplicateRow(
                    f"Duplicate row: {row.topic!r} from {row.source!r}.",
                    "Must hold each topic once for each source.",
                )
            seen.add(key)
        return self

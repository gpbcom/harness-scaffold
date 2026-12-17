from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.setup.interview.coverage.row.exception import (
    SECoverageRowInvalidCoveredBy,
    SECoverageRowInvalidGap,
    SECoverageRowInvalidGroup,
    SECoverageRowInvalidSource,
    SECoverageRowInvalidTopic,
)
from hscaffold.model.module.setup.interview.model import InterviewModel
from hscaffold.model.module.setup.interview.topic.condition.condition import TopicCondition


class CoverageRow(InterviewModel):
    """One SimpleERP topic and the catalogue topics that cover it (BR-F11-02).

    Attributes:
        GROUP_MIN (ClassVar[int]): The lowest group.
        GROUP_MAX (ClassVar[int]): The highest group.
        topic (str): The SimpleERP topic, such as ``REQ-T01-01 A database per company``.
        group (int): The group of the topic, from ``GROUP_MIN`` to ``GROUP_MAX``.
        source (str): The path of SimpleERP's repository the topic comes from, written as text.
        covered_by (List[str]): The IDs of the catalogue topics that cover it.
        gap (Optional[str]): The reason no topic covers it, or None.
    """

    GROUP_MIN: ClassVar[int] = 1
    GROUP_MAX: ClassVar[int] = 5

    topic: str = Field(description="The SimpleERP topic.")
    group: int = Field(description="The group of the topic, from 1 to 5.")
    source: str = Field(description="The path of SimpleERP's repository the topic comes from, written as text.")
    covered_by: List[str] = Field(default_factory=list, description="The IDs of the topics that cover it.")
    gap: Optional[str] = Field(default=None, description="The reason no topic covers it.")

    @field_validator("topic", mode="before")
    def validate_topic(cls, value: JsonValue) -> str:
        """Check the topic.

        Args:
            value (JsonValue): The raw topic.

        Returns:
            str: The stripped topic.

        Raises:
            SECoverageRowInvalidTopic: If it is not a text that is not empty.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SECoverageRowInvalidTopic(f"Invalid topic: {value!r}.", "Must be a text that is not empty.")

    @field_validator("group", mode="before")
    def validate_group(cls, value: JsonValue) -> int:
        """Check the group.

        Args:
            value (JsonValue): The raw group.

        Returns:
            int: The group.

        Raises:
            SECoverageRowInvalidGroup: If it is not an integer in range, or is a bool.
        """
        if isinstance(value, int) and not isinstance(value, bool) and cls.GROUP_MIN <= value <= cls.GROUP_MAX:
            return value
        raise SECoverageRowInvalidGroup(
            f"Invalid group: {value!r}.",
            f"Must be a whole number from {cls.GROUP_MIN} to {cls.GROUP_MAX}.",
        )

    @field_validator("source", mode="before")
    def validate_source(cls, value: JsonValue) -> str:
        """Check the source.

        Args:
            value (JsonValue): The raw source.

        Returns:
            str: The stripped source.

        Raises:
            SECoverageRowInvalidSource: If it is not a text that is not empty.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SECoverageRowInvalidSource(f"Invalid source: {value!r}.", "Must be a path written as text.")

    @field_validator("covered_by", mode="before")
    def validate_covered_by(cls, value: JsonValue) -> List[str]:
        """Check the IDs of the covering topics.

        Args:
            value (JsonValue): The raw list, or None.

        Returns:
            List[str]: The IDs, or an empty list for None.

        Raises:
            SECoverageRowInvalidCoveredBy: If it is not a list of distinct topic IDs.
        """
        if value is None:
            return []
        if isinstance(value, list):
            ids = [item for item in value if isinstance(item, str) and TopicCondition.TOPIC_ID.match(item)]
            if len(ids) == len(value) and len(set(ids)) == len(ids):
                return ids
        raise SECoverageRowInvalidCoveredBy(
            f"Invalid covered-by: {value!r}.",
            "Must be a list of distinct topic IDs such as TT-29 or FT-06.",
        )

    @field_validator("gap", mode="before")
    def validate_gap(cls, value: JsonValue) -> Optional[str]:
        """Check the reason of the gap.

        Args:
            value (JsonValue): The raw reason, or None.

        Returns:
            Optional[str]: The stripped reason, or None.

        Raises:
            SECoverageRowInvalidGap: If it is not a text that is not empty.
        """
        if value is None:
            return None
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SECoverageRowInvalidGap(f"Invalid gap: {value!r}.", "Must be a reason that is not empty.")

    @model_validator(mode="after")
    def validate_coverage_row(self) -> CoverageRow:  # noqa: N804
        """Check that a gap is set only when no topic covers the row.

        Returns:
            CoverageRow: The model.

        Raises:
            SECoverageRowInvalidGap: If a gap is set while covered-by is not empty.
        """
        if self.gap is not None and self.covered_by:
            raise SECoverageRowInvalidGap(
                f"Invalid gap: {self.gap!r}.",
                "Must be left out when covered-by is not empty.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def is_gap(self) -> bool:
        """Tell whether the row is a declared gap.

        Returns:
            bool: True when a gap reason is set.
        """
        return self.gap is not None

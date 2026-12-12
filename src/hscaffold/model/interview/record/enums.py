from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class RecordStatus(StrEnum):
    """Status of the interview record.

    Attributes:
        CONFIRMED: The person confirmed the record.
        DRAFT: The interview is being written.
        IN_REVIEW: The person is reviewing the record.
    """

    CONFIRMED = "confirmed"
    DRAFT = "draft"
    IN_REVIEW = "in-review"

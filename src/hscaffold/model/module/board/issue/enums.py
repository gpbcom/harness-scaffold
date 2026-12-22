from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class CustomerIssueKind(StrEnum):
    """The kind of a customer issue.

    Attributes:
        BUG: A defect a customer reports.
        FEATURE: A feature a customer asks for.
    """

    BUG = "bug"
    FEATURE = "feature"

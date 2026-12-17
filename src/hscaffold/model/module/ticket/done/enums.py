from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class DoneStatus(StrEnum):
    """Verdict of one check of the done check.

    Attributes:
        FAILED: The check ran and failed.
        NOT_APPLICABLE: The check does not apply to the ticket, for a reason.
        PASSED: The check ran and passed.
    """

    FAILED = "failed"
    NOT_APPLICABLE = "not-applicable"
    PASSED = "passed"

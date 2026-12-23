from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class CheckStatus(StrEnum):
    """Status of one check of the done check, as the verdict file holds it.

    Attributes:
        FAILED: The check ran and failed.
        PASSED: The check ran and passed.
        SKIPPED: The check did not run, which is never a pass.
        TIMED_OUT: The check ran past its time limit, which is never a pass.
    """

    FAILED = "failed"
    PASSED = "passed"
    SKIPPED = "skipped"
    TIMED_OUT = "timed-out"

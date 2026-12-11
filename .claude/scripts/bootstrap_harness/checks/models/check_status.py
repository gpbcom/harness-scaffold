from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class CheckStatus(StrEnum):
    """What the done check found for one check of its verdict file (REQ-T06-12).

    Attributes:
        PASSED (str): The check ran and exited with 0.
        FAILED (str): The check ran and exited with another code.
        SKIPPED (str): The check did not run, and its reason says why.
        TIMED_OUT (str): The check ran past its time limit and was stopped.
    """

    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"
    TIMED_OUT = "timed-out"

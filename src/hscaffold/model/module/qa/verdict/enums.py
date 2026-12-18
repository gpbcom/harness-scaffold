from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ScriptStatus(StrEnum):
    """Status of one scenario script after its attempts.

    Attributes:
        PASS: Every ``then`` line held.
        FAIL: A ``then`` line failed on every attempt.
        FLAKY: The script failed on some attempts and passed on others.
    """

    PASS = "pass"
    FAIL = "fail"
    FLAKY = "flaky"

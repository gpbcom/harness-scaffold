from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class AgentRole(StrEnum):
    """The role of an agent kind in a plan.

    Attributes:
        CODE: Builds code, and needs a task of the tests role before it (BR-F5-02).
        OTHER: Writes no testable code, such as documents or configuration.
        TESTS: Writes tests.
    """

    CODE = "code"
    OTHER = "other"
    TESTS = "tests"

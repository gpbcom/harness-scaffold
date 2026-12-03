from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class VerificationState(StrEnum):
    """The state of the verification of one candidate commit (E-F25-22).

    Attributes:
        RUNNING (str): The checks of the commit are being run.
        CHECKED (str): Every required check passed and the code reviewer has not judged yet.
        CHANGES_REQUESTED (str): A check failed or the code reviewer asked for changes.
        BLOCKED (str): A required check cannot run.
        PASSED (str): The code reviewer passed the commit.
        SUPERSEDED (str): The code moved on to another commit.
    """

    RUNNING = "Running"
    CHECKED = "Checked"
    CHANGES_REQUESTED = "Changes requested"
    BLOCKED = "Blocked"
    PASSED = "Passed"
    SUPERSEDED = "Superseded"

from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ReportOutcome(StrEnum):
    """How one adoption run ended (E-F2-03).

    Attributes:
        FAILED: The run failed.
        INSTALLED: The harness was installed.
        PARTIAL: The harness was installed and the doctor failed.
        UNCHANGED: The run changed nothing.
    """

    FAILED = "failed"
    INSTALLED = "installed"
    PARTIAL = "partial"
    UNCHANGED = "unchanged"

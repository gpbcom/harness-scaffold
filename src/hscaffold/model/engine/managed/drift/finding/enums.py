from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class DriftState(StrEnum):
    """State of a managed file that failed the drift check.

    Attributes:
        DRIFTED: The file exists and its content differs from the manifest.
        MISSING: The file is listed in the manifest but is absent.
        UNREADABLE: The file exists but the system cannot read it.
    """

    DRIFTED = "drifted"
    MISSING = "missing"
    UNREADABLE = "unreadable"

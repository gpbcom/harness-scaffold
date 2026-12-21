from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class MockupOutcome(StrEnum):
    """What a run did with one mock-up.

    Attributes:
        FAILED: The mock-up could not be drawn.
        KEPT: The mock-up on disk was up to date and was kept.
        SKELETON: A skeleton was written, to be drawn later.
        WRITTEN: The mock-up was drawn and written.
    """

    FAILED = "failed"
    KEPT = "kept"
    SKELETON = "skeleton"
    WRITTEN = "written"


@unique
class MockupReportFormat(StrEnum):
    """Format of the report of a mock-up run.

    Attributes:
        JSON: A JSON document.
        TEXT: Plain text.
    """

    JSON = "json"
    TEXT = "text"

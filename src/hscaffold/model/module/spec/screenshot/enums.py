from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ScreenshotOutcome(StrEnum):
    """What a run did with one screenshot.

    Attributes:
        FAILED: The screenshot could not be taken.
        KEPT: The screenshot on disk was up to date and was kept.
        NOT_CAPTURED: No capture tool was available to take it.
        WRITTEN: The screenshot was taken and written.
    """

    FAILED = "failed"
    KEPT = "kept"
    NOT_CAPTURED = "not-captured"
    WRITTEN = "written"


@unique
class ScreenshotReportFormat(StrEnum):
    """Format of the report of a screenshot run.

    Attributes:
        JSON: A JSON document.
        TEXT: Plain text.
    """

    JSON = "json"
    TEXT = "text"

from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class FreshnessCheck(StrEnum):
    """Check of the freshness report that made a finding.

    Attributes:
        MANIFEST: The check of the screenshot manifest.
        MOCKUP: The check of the mock-ups.
        PAGE: The check of the screen pages.
        SCREENSHOT: The check of the screenshots.
    """

    MANIFEST = "manifest"
    MOCKUP = "mock-up"
    PAGE = "page"
    SCREENSHOT = "screenshot"


@unique
class FreshnessProblem(StrEnum):
    """What is wrong with the subject of a freshness finding.

    Attributes:
        INVALID: It does not have the expected content.
        MISSING: It does not exist.
        NOT_CAPTURED: The screenshot is not captured.
        ORPHANED: No screen state asks for it.
        STALE: Its sources changed after it was made.
        UNREADABLE: It cannot be read.
        WRONG_SIZE: It does not have the size of its device.
    """

    INVALID = "invalid"
    MISSING = "missing"
    NOT_CAPTURED = "not-captured"
    ORPHANED = "orphaned"
    STALE = "stale"
    UNREADABLE = "unreadable"
    WRONG_SIZE = "wrong-size"


@unique
class FreshnessReportFormat(StrEnum):
    """Format of the freshness report.

    Attributes:
        JSON: The report as JSON.
        TEXT: The report as plain text.
    """

    JSON = "json"
    TEXT = "text"


@unique
class FreshnessStatus(StrEnum):
    """Weight of a freshness finding.

    Attributes:
        FAIL: The finding fails the check.
        NOTE: The finding is reported and does not fail the check.
    """

    FAIL = "fail"
    NOTE = "note"

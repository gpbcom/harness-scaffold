from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class SpecCheckName(StrEnum):
    """Name of one check of the specification checker.

    Attributes:
        FLOWCHARTS: The check of the flowcharts.
        IDS: The check of the IDs.
        LINKS: The check of the links.
        NAVIGATION: The check of the navigation.
        RELEASES: The check of the releases page.
        SECTIONS: The check of the sections.
    """

    FLOWCHARTS = "flowcharts"
    IDS = "ids"
    LINKS = "links"
    NAVIGATION = "navigation"
    RELEASES = "releases"
    SECTIONS = "sections"


@unique
class SpecReportFormat(StrEnum):
    """Format of the report of the specification checker.

    Attributes:
        JSON: The report as JSON.
        TEXT: The report as plain text.
    """

    JSON = "json"
    TEXT = "text"

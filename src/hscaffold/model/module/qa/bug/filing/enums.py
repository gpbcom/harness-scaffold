from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class FilingStatus(StrEnum):
    """What the filing of one finding did.

    Attributes:
        DUPLICATE: The tool holds it as the duplicate of another issue.
        FILED: It was filed as a new issue.
        HELD: The cap was reached, so it was held for a later run.
        NOT_FILED: It is no bug, so it is not filed.
        REOPENED: The stored issue was closed, so it is recorded as reopened. The tool's item is not reopened.
        SEEN_AGAIN: An open issue already holds it. It is recorded as seen again, and no comment is added.
        UNFILED: Nothing could be filed, as the tool stopped answering.
        WONT_FIX: The maintainer decided not to fix it, so it is left alone.
    """

    DUPLICATE = "duplicate"
    FILED = "filed"
    HELD = "held"
    NOT_FILED = "not-filed"
    REOPENED = "reopened"
    SEEN_AGAIN = "seen-again"
    UNFILED = "unfiled"
    WONT_FIX = "wont-fix"


@unique
class SinkKind(StrEnum):
    """Where the filing of a run writes.

    Attributes:
        FILE: A file sink, when no project management tool is set.
        TOOL: The project management adapter.
    """

    FILE = "file"
    TOOL = "tool"

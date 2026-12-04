from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class LineKind(StrEnum):
    """Kind of a line of output, which picks its icon, word, marker and colour.

    Attributes:
        DONE: A step that finished.
        FAILED: A step that failed.
        INFORMATION: A piece of information.
        NEXT_STEP: A suggestion of what to do next.
        REFUSED: A request that was refused.
        RUNNING: A step that is under way.
        SKIPPED: A step that was left out.
        WAITING: A step that waits.
        WARNING: A degraded result or a caution.
    """

    DONE = "done"
    FAILED = "failed"
    INFORMATION = "information"
    NEXT_STEP = "next-step"
    REFUSED = "refused"
    RUNNING = "running"
    SKIPPED = "skipped"
    WAITING = "waiting"
    WARNING = "warning"


@unique
class ThemeRole(StrEnum):
    """Role of a colour in the theme.

    Attributes:
        ACCENT: Emphasis.
        ERROR: A failure.
        INFORMATION: Information.
        MUTED: What is of little importance.
        RUNNING: Work under way.
        SUCCESS: Success.
        WARNING: A caution.
    """

    ACCENT = "accent"
    ERROR = "error"
    INFORMATION = "information"
    MUTED = "muted"
    RUNNING = "running"
    SUCCESS = "success"
    WARNING = "warning"

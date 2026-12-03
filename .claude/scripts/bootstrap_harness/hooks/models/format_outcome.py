from __future__ import annotations

# Standard library imports
from typing import NamedTuple, Optional


class FormatOutcome(NamedTuple):
    """What formatting one edited file came to, for the PostToolUse hook to report.

    Attributes:
        code (int): The exit code of the hook: 0 when the file is formatted or skipped, 2 when the formatter failed.
        message (Optional[str]): What the hook prints on stderr, or ``None`` when it prints nothing.
    """

    code: int
    message: Optional[str]

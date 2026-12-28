from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple


class HelpEntry(NamedTuple):
    """One command or group of a command line, with the long names of its options."""

    path: str
    options: List[str]

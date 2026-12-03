from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple


class StagedTidy(NamedTuple):
    """What the pre-commit step did to the staged files, and what it refuses.

    Attributes:
        formatted (List[str]): The staged Python files it formatted and staged again.
        redrawn (List[str]): The README folders whose graph it redrew and staged.
        refusals (List[str]): One line for each file or folder it cannot tidy without staging unstaged work.
        notes (List[str]): What it left as it is because a tool is missing or failed.
    """

    formatted: List[str]
    redrawn: List[str]
    refusals: List[str]
    notes: List[str]

from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple


class DiffHunk(NamedTuple):
    """One hunk of a zero-context diff.

    Attributes:
        old_line (int): The first line of the hunk in the old file.
        new_line (int): The first line of the hunk in the new file.
        removed (List[str]): The removed lines, without their ``-``.
        added (List[str]): The added lines, without their ``+``.
    """

    old_line: int
    new_line: int
    removed: List[str]
    added: List[str]

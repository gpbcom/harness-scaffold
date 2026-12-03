from __future__ import annotations

# Standard library imports
from typing import NamedTuple, Optional


class SpecIdCitation(NamedTuple):
    """One specification ID written in a file.

    Attributes:
        line (int): The line of the citation, from 1.
        column (int): The offset of the citation in its line, from 0, in characters.
        text (str): The ID as written.
        spec_id (str): The canonical ID, such as ``UC-F6-01``.
        page (Optional[str]): The page of the ID relative to the root, in POSIX form, or ``None`` when none carries it.
    """

    line: int
    column: int
    text: str
    spec_id: str
    page: Optional[str]

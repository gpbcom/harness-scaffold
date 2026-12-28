from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple


class TranscriptCommand(NamedTuple):
    """One ``$ hscaffold`` command of a manual page, with the output the page shows.

    Attributes:
        page (str): The page's file name, such as ``f05-tickets.md``.
        line (int): The 1-based line of the ``$`` line in the page.
        text (str): The command as written after the prompt.
        arguments (List[str]): The words after ``hscaffold``.
        expected (str): The output lines of the page, empty when there are none.
    """

    page: str
    line: int
    text: str
    arguments: List[str]
    expected: str

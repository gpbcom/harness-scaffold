from __future__ import annotations

# Standard library imports
from typing import NamedTuple


class EventRow(NamedTuple):
    """One row of the 📝 Events table of a ``PROGRESS.md``.

    Attributes:
        when (str): The time of the event.
        event (str): What happened.
        by (str): Who did it.
        result (str): How it ended.
    """

    when: str
    event: str
    by: str
    result: str

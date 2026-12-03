from __future__ import annotations

# Standard library imports
from typing import NamedTuple


class FieldWait(NamedTuple):
    """The external item a ticket only exists after, and when it runs.

    Attributes:
        after (str): The ID of the external item that must have happened first.
        start (str): The first day of the ticket, as an ISO date.
        end (str): The last day of the ticket, as an ISO date.
    """

    after: str
    start: str
    end: str

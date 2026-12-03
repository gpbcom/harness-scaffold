from __future__ import annotations

# Standard library imports
from typing import NamedTuple


class SpecLink(NamedTuple):
    """One link of a ``TICKET.md`` to a specification or design page.

    Attributes:
        text (str): The text of the link, as the ticket writes it.
        href (str): The target of the link, relative to ``docs/tickets/<ID>/``, with its anchor.
    """

    text: str
    href: str

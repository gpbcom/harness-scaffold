from __future__ import annotations

# Standard library imports
from dataclasses import dataclass
from typing import List

# First-party imports
from bootstrap_harness.tickets.models.spec_link import SpecLink


@dataclass(frozen=True)
class SpecReferences:
    """The specification links of one ``TICKET.md``, and the problems of those links (TKT-2).

    Attributes:
        links (List[SpecLink]): Each link to a specification or design page, once each, in the order of the ticket.
        problems (List[str]): What is wrong with them: a page or an anchor that does not exist, or no link at all.
    """

    links: List[SpecLink]
    problems: List[str]

from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple


class ImporterFindings(NamedTuple):
    """What the importers of the names a plan changes say of it.

    Attributes:
        problems (List[str]): What refuses the plan: an importer inside the ticket's areas that no task owns, or a
            changed name the tree does not hold.
        warnings (List[str]): The importers outside the ticket's areas that no task owns.
    """

    problems: List[str]
    warnings: List[str]

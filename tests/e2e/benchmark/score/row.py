from __future__ import annotations

# Standard library imports
from typing import Dict, NamedTuple, Optional

# First-party imports
from tests.e2e.benchmark.catalog.criterion import Criterion


class ScoredCriterion(NamedTuple):
    """One criterion re-scored on what was measured.

    Attributes:
        criterion (Criterion): The criterion of the catalogue.
        values (Dict[str, Optional[float]]): The value of each contender, summed over its samples, ``None`` when not
            measured.
        ranks (Dict[str, int]): The rank of each measured contender, 1 the best, dense, ties sharing a rank.
        winner (Optional[str]): The one strictly best contender, ``None`` on a tie for best or when any contender is
            not measured.
    """

    criterion: Criterion
    values: Dict[str, Optional[float]]
    ranks: Dict[str, int]
    winner: Optional[str]

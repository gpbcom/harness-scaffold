from __future__ import annotations

# Standard library imports
from typing import Dict, List, NamedTuple, Tuple

# First-party imports
from tests.e2e.benchmark.score.gap import CriterionGap
from tests.e2e.benchmark.score.row import ScoredCriterion


class ScoreMatrix(NamedTuple):
    """The re-scored matrix of the head-to-head.

    Attributes:
        rows (List[ScoredCriterion]): One row per scored criterion, in the catalogue's order.
        gaps (List[CriterionGap]): The criteria the subject does not strictly win, in the catalogue's order.
        versions (Dict[str, str]): The version of each contender that ran.
        usage (Dict[str, Tuple[int, float]]): The input plus output tokens and the cost in USD of each contender that
            ran, over every step of every sample.
        tracked (List[str]): The items tracked beside the matrix and not scored.
    """

    rows: List[ScoredCriterion]
    gaps: List[CriterionGap]
    versions: Dict[str, str]
    usage: Dict[str, Tuple[int, float]]
    tracked: List[str]

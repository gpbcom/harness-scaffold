from __future__ import annotations

# Standard library imports
from typing import Dict, List, NamedTuple

# First-party imports
from tests.e2e.benchmark.step.result import MeasuredStep


class ContenderMeasures(NamedTuple):
    """What one contender measured on one sample.

    Attributes:
        contender (str): The contender measured.
        sample (str): The sample project.
        version (str): The version of the contender that ran.
        values (Dict[str, float]): Every measure and check of the catalogue, by name.
        steps (List[MeasuredStep]): The measured steps.
    """

    contender: str
    sample: str
    version: str
    values: Dict[str, float]
    steps: List[MeasuredStep]

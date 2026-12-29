from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple, Optional

# First-party imports
from tests.layout.documentation.benchmark.data.source import Source


class Cell(NamedTuple):
    """What one contender does on one criterion (REQ-T11-10).

    Attributes:
        contender (str): The id of the contender.
        criterion (str): The id of the criterion.
        score (str): The symbol of the score.
        words (str): The score in words.
        sources (List[Source]): The pages the score rests on.
        evidence (Optional[str]): The relative link to the evidence from ``docs/benchmark/``, ``None`` without one.
        judgement (bool): Whether the score is a judgement.
        value (Optional[str]): The value shown with the score, ``None`` without one.
    """

    contender: str
    criterion: str
    score: str
    words: str
    sources: List[Source]
    evidence: Optional[str]
    judgement: bool
    value: Optional[str]

from __future__ import annotations

# Standard library imports
from typing import NamedTuple, Optional


class CriterionVerdict(NamedTuple):
    """Whether the subject beats the plain session on one criterion (REQ-T11-07, criterion 4).

    Attributes:
        criterion_id (str): The ID of the criterion.
        title (str): The title of the criterion.
        subject (Optional[float]): The subject's value on the criterion's measure, ``None`` when not measured.
        baseline (Optional[float]): The plain session's value, ``None`` when not measured.
        beaten (Optional[bool]): ``True`` when the subject is strictly better in the criterion's direction, ``False``
            when not, a tie included, ``None`` when either value is not measured.
    """

    criterion_id: str
    title: str
    subject: Optional[float]
    baseline: Optional[float]
    beaten: Optional[bool]

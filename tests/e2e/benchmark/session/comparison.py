from __future__ import annotations

# Standard library imports
from typing import List, Optional

# First-party imports
from tests.e2e.benchmark.score.matrix import ScoreMatrix
from tests.e2e.benchmark.session.verdict import CriterionVerdict


class PlainSessionComparison:
    """Compares the subject with a plain session, criterion by criterion (REQ-T11-07, criterion 4).

    Attributes:
        subject (str): The contender the comparison is about.
        baseline (str): The contender the subject is compared with.
    """

    def __init__(self, subject: str = "harness-scaffold", baseline: str = "plain-session") -> None:
        """Name the two contenders compared.

        Args:
            subject (str): The contender the comparison is about.
            baseline (str): The contender the subject is compared with.
        """
        self.subject = subject
        self.baseline = baseline

    ############################
    # Internal Helpers Methods #
    ############################

    def _beaten(self, better: str, subject: Optional[float], baseline: Optional[float]) -> Optional[bool]:
        """Tell whether the subject's value is strictly better than the baseline's.

        Args:
            better (str): The direction that is better, ``higher`` or ``lower``.
            subject (Optional[float]): The subject's value, ``None`` when not measured.
            baseline (Optional[float]): The baseline's value, ``None`` when not measured.

        Returns:
            Optional[bool]: ``True`` when strictly better, ``False`` when not, ``None`` when either is not measured.

        Raises:
            ValueError: If ``better`` is neither ``higher`` nor ``lower``.
        """
        match better:
            case "higher":
                return None if subject is None or baseline is None else subject > baseline
            case "lower":
                return None if subject is None or baseline is None else subject < baseline
            case _:
                raise ValueError(f"Invalid better: {better!r}. Must be higher or lower.")

    ############################
    # Publicly Exposed Methods #
    ############################

    def verdicts(self, matrix: ScoreMatrix) -> List[CriterionVerdict]:
        """Give the verdict of each criterion of the matrix.

        Args:
            matrix (ScoreMatrix): The re-scored matrix.

        Returns:
            List[CriterionVerdict]: One verdict per row, in the order of the rows.

        Raises:
            ValueError: If a criterion's direction is neither ``higher`` nor ``lower``.
        """
        verdicts: List[CriterionVerdict] = []
        for row in matrix.rows:
            criterion = row.criterion
            subject = row.values.get(self.subject)
            baseline = row.values.get(self.baseline)
            beaten = self._beaten(criterion.better, subject, baseline)
            verdicts.append(CriterionVerdict(criterion.id, criterion.title, subject, baseline, beaten))
        return verdicts

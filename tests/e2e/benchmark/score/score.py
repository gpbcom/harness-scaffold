from __future__ import annotations

# Standard library imports
from math import fsum
from typing import Dict, List, Optional, Sequence, Tuple

# First-party imports
from tests.e2e.benchmark.catalog.criterion import Criterion
from tests.e2e.benchmark.measure.measure import ContenderMeasures
from tests.e2e.benchmark.score.gap import CriterionGap
from tests.e2e.benchmark.score.matrix import ScoreMatrix
from tests.e2e.benchmark.score.row import ScoredCriterion


class HeadToHeadScore:
    """Re-score each criterion of the catalogue on what was measured.

    Attributes:
        criteria (List[Criterion]): The criteria to score, in the catalogue's order.
        contenders (List[str]): The contenders compared.
        tracked (List[str]): The items tracked beside the matrix and not scored.
        subject (str): The contender whose gaps are listed.
    """

    def __init__(
        self,
        criteria: Sequence[Criterion],
        contenders: Sequence[str],
        tracked: Sequence[str],
        subject: str = "harness-scaffold",
    ) -> None:
        """Keep what the measures are scored against.

        Args:
            criteria (Sequence[Criterion]): The criteria to score, in the catalogue's order.
            contenders (Sequence[str]): The contenders compared.
            tracked (Sequence[str]): The items tracked beside the matrix and not scored.
            subject (str): The contender whose gaps are listed.
        """
        self.criteria = list(criteria)
        self.contenders = list(contenders)
        self.tracked = list(tracked)
        self.subject = subject

    ############################
    # Internal Helpers Methods #
    ############################

    def _value(self, measure: str, runs: Sequence[ContenderMeasures], samples: int) -> Optional[float]:
        """Sum one measure of one contender over the samples.

        Args:
            measure (str): The measure to sum.
            runs (Sequence[ContenderMeasures]): What the contender measured, one per sample.
            samples (int): How many samples the head-to-head measured.

        Returns:
            Optional[float]: The sum, ``None`` when any sample lacks the measure.
        """
        measured = [run for run in runs if measure in run.values]
        if not measured or len({run.sample for run in measured}) < samples:
            return None
        return fsum(run.values[measure] for run in measured)

    def _ranks(self, better: str, values: Dict[str, Optional[float]]) -> Dict[str, int]:
        """Rank the measured contenders, the best first.

        Args:
            better (str): Which value wins, ``higher`` or ``lower``.
            values (Dict[str, Optional[float]]): The value of each contender.

        Returns:
            Dict[str, int]: The dense rank of each measured contender.

        Raises:
            ValueError: When ``better`` is neither ``higher`` nor ``lower``.
        """
        measured = {name: value for name, value in values.items() if value is not None}
        match better:
            case "higher":
                ordered = sorted(set(measured.values()), reverse=True)
            case "lower":
                ordered = sorted(set(measured.values()))
            case _:
                raise ValueError(f"Invalid better: {better!r}. Must be higher or lower.")
        return {name: ordered.index(value) + 1 for name, value in measured.items()}

    def _row(self, criterion: Criterion, runs: Dict[str, List[ContenderMeasures]], samples: int) -> ScoredCriterion:
        """Score one criterion.

        Args:
            criterion (Criterion): The criterion to score.
            runs (Dict[str, List[ContenderMeasures]]): What each contender measured.
            samples (int): How many samples the head-to-head measured.

        Returns:
            ScoredCriterion: The values, the ranks and the winner.
        """
        values = {name: self._value(criterion.measure, runs[name], samples) for name in self.contenders}
        ranks = self._ranks(criterion.better, values)
        best = [name for name, rank in ranks.items() if rank == 1]
        winner = best[0] if len(best) == 1 and len(ranks) == len(values) else None
        return ScoredCriterion(criterion=criterion, values=values, ranks=ranks, winner=winner)

    def _gap(self, row: ScoredCriterion) -> CriterionGap:
        """Say why the subject does not win one criterion.

        Args:
            row (ScoredCriterion): A row the subject is not the winner of.

        Returns:
            CriterionGap: The reason and the next step.
        """
        if any(value is None for value in row.values.values()):
            reason = "not-measured"
        elif row.ranks.get(self.subject) == 1:
            reason = "tie"
        else:
            reason = "loss"
        return CriterionGap(criterion_id=row.criterion.id, reason=reason, next_step=row.criterion.next_step)

    def _usage(self, runs: Sequence[ContenderMeasures]) -> Tuple[int, float]:
        """Sum the tokens and the cost of one contender.

        Args:
            runs (Sequence[ContenderMeasures]): What the contender measured.

        Returns:
            Tuple[int, float]: The input plus output tokens, and the cost in USD.
        """
        steps = [step for run in runs for step in run.steps]
        tokens = sum(step.input_tokens + step.output_tokens for step in steps)
        return tokens, fsum(step.cost_usd for step in steps)

    ############################
    # Publicly Exposed Methods #
    ############################

    def score(self, measures: Sequence[ContenderMeasures]) -> ScoreMatrix:
        """Re-score the criteria on the measures and list the gaps of the subject.

        Args:
            measures (Sequence[ContenderMeasures]): What each contender measured on each sample.

        Returns:
            ScoreMatrix: The rows, the gaps, the versions, the usage and the tracked items.

        Raises:
            ValueError: When a criterion's ``better`` is neither ``higher`` nor ``lower``.

        Notes:
            - A contender that lacks a measure on any measured sample is not measured: a partial sum would win a
              ``lower`` is better criterion.
        """
        runs = {name: [run for run in measures if run.contender == name] for name in self.contenders}
        samples = len({run.sample for contender_runs in runs.values() for run in contender_runs})
        rows = [self._row(criterion, runs, samples) for criterion in self.criteria if criterion.id not in self.tracked]
        return ScoreMatrix(
            rows=rows,
            gaps=[self._gap(row) for row in rows if row.winner != self.subject],
            versions={name: contender_runs[0].version for name, contender_runs in runs.items() if contender_runs},
            usage={name: self._usage(contender_runs) for name, contender_runs in runs.items() if contender_runs},
            tracked=list(self.tracked),
        )

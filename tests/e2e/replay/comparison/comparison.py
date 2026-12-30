from __future__ import annotations

# Standard library imports
from typing import Dict, List, Sequence, Tuple

# First-party imports
from tests.e2e.benchmark.measure.measure import ContenderMeasures
from tests.e2e.benchmark.spread.spread import MeasureSpread
from tests.e2e.benchmark.spread.summary import RunSummary
from tests.e2e.replay.comparison.delta import MeasureDelta


class ReplayComparison:
    """Compares a changed version with the current one, or with the recorded baseline, and flags it (REQ-T11-07).

    Attributes:
        better (Dict[str, str]): The better direction of each compared measure, ``higher`` or ``lower``.
        model_measures (List[str]): The measures that depend on a model, which are spread across the runs.
        flag_measures (List[str]): The measures that flag the change when one of them is worse.
    """

    def __init__(self, better: Dict[str, str], model_measures: Sequence[str], flag_measures: Sequence[str]) -> None:
        """Create the comparison of two versions.

        Args:
            better (Dict[str, str]): The better direction of each compared measure.
            model_measures (Sequence[str]): The measures that depend on a model.
            flag_measures (Sequence[str]): The measures that flag the change when one of them is worse.
        """
        self.better: Dict[str, str] = dict(better)
        self.model_measures: List[str] = list(model_measures)
        self.flag_measures: List[str] = list(flag_measures)

    ############################
    # Internal Helpers Methods #
    ############################

    def _indexed(self, spreads: Sequence[MeasureSpread]) -> Dict[Tuple[str, str], MeasureSpread]:
        """Index the spreads of one side by sample and measure.

        Args:
            spreads (Sequence[MeasureSpread]): The spreads of one version.

        Returns:
            Dict[Tuple[str, str], MeasureSpread]: The spread of each sample and measure.

        Raises:
            ValueError: If two spreads hold the same sample and measure.
        """
        indexed = {(spread.sample, spread.measure): spread for spread in spreads}
        if len(indexed) != len(spreads):
            raise ValueError("Invalid spreads: a pair is repeated. Each sample and measure must appear once.")
        return indexed

    ############################
    # Publicly Exposed Methods #
    ############################

    def worse(self, better: str, current: MeasureSpread, changed: MeasureSpread) -> bool:
        """Say whether the changed version is worse than the current one beyond the current spread.

        Args:
            better (str): The direction that is better, ``higher`` or ``lower``.
            current (MeasureSpread): The spread of the current version.
            changed (MeasureSpread): The spread of the changed version.

        Returns:
            bool: Whether the changed median is outside the current spread, on the worse side.

        Raises:
            ValueError: If the direction is neither ``higher`` nor ``lower``.
        """
        match better:
            case "lower":
                return changed.median > current.high
            case "higher":
                return changed.median < current.low
            case _:
                raise ValueError(f"Invalid direction: {better!r}. Must be 'higher' or 'lower'.")

    def spreads(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[MeasureSpread]:
        """Give the spread of each model measure across the runs, as the head-to-head does.

        Args:
            runs (Sequence[Sequence[ContenderMeasures]]): The measures of each run.

        Returns:
            List[MeasureSpread]: The spreads, sorted by contender, sample and measure.

        Raises:
            ValueError: If there is no run, or two runs do not hold the same contenders and samples.
        """
        return RunSummary(self.model_measures).spreads(runs)

    def compare(self, current: Sequence[MeasureSpread], changed: Sequence[MeasureSpread]) -> List[MeasureDelta]:
        """Compare the two versions on each reference ticket and measure that has a direction.

        Args:
            current (Sequence[MeasureSpread]): The spreads of the current version, or of the recorded baseline.
            changed (Sequence[MeasureSpread]): The spreads of the changed version.

        Returns:
            List[MeasureDelta]: One delta per ticket and measure, sorted by ticket then measure.

        Raises:
            ValueError: If a side repeats a sample and measure, or the two sides do not hold the same ones.
        """
        before = self._indexed(current)
        after = self._indexed(changed)
        if before.keys() != after.keys():
            raise ValueError("Invalid spreads: the sides differ. Both must hold the same samples and measures.")
        return [
            MeasureDelta(
                ticket=ticket,
                measure=measure,
                better=self.better[measure],
                current=before[ticket, measure],
                changed=after[ticket, measure],
                worse=self.worse(self.better[measure], before[ticket, measure], after[ticket, measure]),
            )
            for ticket, measure in sorted(before)
            if measure in self.better
        ]

    def flagged(self, deltas: Sequence[MeasureDelta]) -> bool:
        """Say whether the change is flagged.

        Args:
            deltas (Sequence[MeasureDelta]): The deltas of the comparison.

        Returns:
            bool: Whether a flag measure is worse on any reference ticket.
        """
        return any(delta.worse and delta.measure in self.flag_measures for delta in deltas)

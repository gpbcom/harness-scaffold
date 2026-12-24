from __future__ import annotations

# Standard library imports
from statistics import median
from typing import Dict, List, Sequence, Set, Tuple

# First-party imports
from tests.e2e.benchmark.measure.measure import ContenderMeasures
from tests.e2e.benchmark.spread.spread import MeasureSpread


class RunSummary:
    """Summarises the repeated runs of the head-to-head (REQ-T11-06, criterion 5).

    Attributes:
        model_measures (Set[str]): The measures that depend on a model, which may differ between runs.
    """

    def __init__(self, model_measures: Sequence[str]) -> None:
        """Create the summary of repeated runs.

        Args:
            model_measures (Sequence[str]): The measures that depend on a model.
        """
        self.model_measures: Set[str] = set(model_measures)

    ############################
    # Internal Helpers Methods #
    ############################

    def _indexed(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[Dict[Tuple[str, str], ContenderMeasures]]:
        """Index the measures of each run by contender and sample.

        Args:
            runs (Sequence[Sequence[ContenderMeasures]]): The measures of each run.

        Returns:
            List[Dict[Tuple[str, str], ContenderMeasures]]: One index per run, in the order of its measures.

        Raises:
            ValueError: If there is no run, or two runs do not hold the same contenders and samples.
        """
        if not runs:
            raise ValueError("Invalid runs: none given. Must hold at least one run.")
        indexed = [{(entry.contender, entry.sample): entry for entry in run} for run in runs]
        if any(run.keys() != indexed[0].keys() for run in indexed):
            raise ValueError("Invalid runs: they differ. Every run must hold the same contenders and samples.")
        return indexed

    def _values(
        self, runs: List[Dict[Tuple[str, str], ContenderMeasures]], pair: Tuple[str, str], name: str
    ) -> List[float]:
        """Give the values of one measure of a contender on a sample.

        Args:
            runs (List[Dict[Tuple[str, str], ContenderMeasures]]): The indexed runs.
            pair (Tuple[str, str]): The contender and the sample.
            name (str): The measure.

        Returns:
            List[float]: The values, from the runs that hold the measure.
        """
        return [run[pair].values[name] for run in runs if name in run[pair].values]

    def _differences(self, runs: List[Dict[Tuple[str, str], ContenderMeasures]], pair: Tuple[str, str]) -> List[str]:
        """Name what differs between runs for a contender on a sample, though no model decides it.

        Args:
            runs (List[Dict[Tuple[str, str], ContenderMeasures]]): The indexed runs.
            pair (Tuple[str, str]): The contender and the sample.

        Returns:
            List[str]: The names of the values that differ, and ``version`` when the version differs.
        """
        entries = [run[pair] for run in runs]
        names = {name for entry in entries for name in entry.values} - self.model_measures
        differing = [name for name in names if len({entry.values.get(name) for entry in entries}) > 1]
        if len({entry.version for entry in entries}) > 1:
            differing.append("version")
        return differing

    ############################
    # Publicly Exposed Methods #
    ############################

    def spreads(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[MeasureSpread]:
        """Give the spread of each model measure of each contender on each sample.

        Args:
            runs (Sequence[Sequence[ContenderMeasures]]): The measures of each run.

        Returns:
            List[MeasureSpread]: The spreads, sorted by contender, sample and measure.

        Raises:
            ValueError: If there is no run, or two runs do not hold the same contenders and samples.
        """
        indexed = self._indexed(runs)
        spreads: List[MeasureSpread] = []
        for pair in sorted(indexed[0]):
            for name in sorted(self.model_measures):
                values = self._values(indexed, pair, name)
                if values:
                    spreads.append(MeasureSpread(*pair, name, median(values), min(values), max(values), len(values)))
        return spreads

    def merged(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[ContenderMeasures]:
        """Give the one set of measures that is scored.

        Args:
            runs (Sequence[Sequence[ContenderMeasures]]): The measures of each run.

        Returns:
            List[ContenderMeasures]: The first run's measures, each model measure replaced by its median.

        Raises:
            ValueError: If there is no run, or two runs do not hold the same contenders and samples.
        """
        indexed = self._indexed(runs)
        merged: List[ContenderMeasures] = []
        for pair, first in indexed[0].items():
            medians = {
                name: median(self._values(indexed, pair, name)) for name in self.model_measures & set(first.values)
            }
            merged.append(first._replace(values={**first.values, **medians}))
        return merged

    def unstable(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[str]:
        """Name what should be equal between runs and is not.

        Args:
            runs (Sequence[Sequence[ContenderMeasures]]): The measures of each run.

        Returns:
            List[str]: ``<contender>/<sample>/<name>`` for each value or version that differs, sorted.

        Raises:
            ValueError: If there is no run, or two runs do not hold the same contenders and samples.
        """
        indexed = self._indexed(runs)
        return sorted(f"{pair[0]}/{pair[1]}/{name}" for pair in indexed[0] for name in self._differences(indexed, pair))

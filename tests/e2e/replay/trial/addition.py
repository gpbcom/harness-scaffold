from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Sequence, Tuple

# First-party imports
from tests.e2e.benchmark.spread.spread import MeasureSpread
from tests.e2e.replay.comparison.comparison import ReplayComparison


class AdditionTrial:
    """Tries a review lens or a higher max-agents for a shipped pack (REQ-T11-07, criterion 6).

    Attributes:
        FINDINGS (ClassVar[str]): The measure of the review findings.
        COST (ClassVar[str]): The measure of the cost in US dollars.
        DONE (ClassVar[str]): The measure of the done check.
        comparison (ReplayComparison): The comparison of the runs with and without the addition.
        finding_cost_max_usd (float): The most one extra finding may cost, in US dollars.

    Notes:
        - The addition enters only when it finds more than it costs. This measure is the plan's proposal, for the
          person to approve.
        - **It finds more than it costs** when it gives more findings, no done check is worse, and the extra cost is
          at most the extra findings times ``finding_cost_max_usd``.
        - Findings and cost are the medians of each reference ticket, summed over the tickets.
    """

    FINDINGS: ClassVar[str] = "review-findings"
    COST: ClassVar[str] = "cost-usd"
    DONE: ClassVar[str] = "done-passed"

    def __init__(self, comparison: ReplayComparison, finding_cost_max_usd: float) -> None:
        """Create the trial of an addition.

        Args:
            comparison (ReplayComparison): The comparison of the runs with and without the addition.
            finding_cost_max_usd (float): The most one extra finding may cost, in US dollars.
        """
        self.comparison: ReplayComparison = comparison
        self.finding_cost_max_usd: float = finding_cost_max_usd

    ############################
    # Internal Helpers Methods #
    ############################

    def _medians(self, spreads: Sequence[MeasureSpread]) -> Dict[str, Dict[str, float]]:
        """Index the medians of one side by ticket and measure.

        Args:
            spreads (Sequence[MeasureSpread]): The spreads of one side.

        Returns:
            Dict[str, Dict[str, float]]: The median of each measure, for each ticket.

        Raises:
            ValueError: If a ticket lacks the findings or the cost.
        """
        medians: Dict[str, Dict[str, float]] = {}
        for spread in spreads:
            medians.setdefault(spread.sample, {})[spread.measure] = spread.median
        for ticket, measures in medians.items():
            if self.FINDINGS not in measures or self.COST not in measures:
                raise ValueError(
                    f"Invalid spreads: ticket {ticket!r} lacks a measure. "  # noqa: E501
                    f"It must hold {self.FINDINGS!r} and {self.COST!r}."
                )
        return medians

    ############################
    # Publicly Exposed Methods #
    ############################

    def gain(self, without: Sequence[MeasureSpread], with_addition: Sequence[MeasureSpread]) -> Tuple[float, float]:
        """Give what the addition finds more, and what it costs more.

        Args:
            without (Sequence[MeasureSpread]): The spreads of the runs without the addition.
            with_addition (Sequence[MeasureSpread]): The spreads of the runs with the addition.

        Returns:
            Tuple[float, float]: The extra findings and the extra cost in US dollars, summed over the tickets.

        Raises:
            ValueError: If a side lacks the findings or the cost for a ticket, or the tickets differ.
        """
        before = self._medians(without)
        after = self._medians(with_addition)
        if before.keys() != after.keys():
            raise ValueError("Invalid spreads: the tickets differ. Both sides must hold the same tickets.")
        findings = sum(after[ticket][self.FINDINGS] - before[ticket][self.FINDINGS] for ticket in before)
        cost_usd = sum(after[ticket][self.COST] - before[ticket][self.COST] for ticket in before)
        return findings, cost_usd

    def enters(self, without: Sequence[MeasureSpread], with_addition: Sequence[MeasureSpread]) -> bool:
        """Say whether the addition enters a shipped pack.

        Args:
            without (Sequence[MeasureSpread]): The spreads of the runs without the addition.
            with_addition (Sequence[MeasureSpread]): The spreads of the runs with the addition.

        Returns:
            bool: Whether it finds more, worsens no done check, and each extra finding costs at most the ceiling.

        Raises:
            ValueError: If the tickets or measures of the two sides differ, or the findings or cost are missing.
        """
        findings, cost_usd = self.gain(without, with_addition)
        deltas = self.comparison.compare(without, with_addition)
        if any(delta.worse for delta in deltas if delta.measure == self.DONE):
            return False
        return findings > 0 and cost_usd <= findings * self.finding_cost_max_usd

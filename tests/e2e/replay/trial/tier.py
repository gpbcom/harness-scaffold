from __future__ import annotations

# Standard library imports
from typing import Dict, Sequence

# First-party imports
from tests.e2e.benchmark.spread.spread import MeasureSpread
from tests.e2e.replay.comparison.comparison import ReplayComparison


class TierTrial:
    """Tries a smaller model tier for one role against the strong-tier baseline (REQ-T11-07, criterion 5).

    Attributes:
        comparison (ReplayComparison): The comparison of a trial with the baseline.
        baseline_tier (str): The tier every role runs on in the baseline.

    Notes:
        - The baseline is one run with every step on ``baseline_tier``.
        - A trial changes the tier of one role only, and is kept only within the baseline's spread.
    """

    def __init__(self, comparison: ReplayComparison, baseline_tier: str = "strong") -> None:
        """Create the trial of a smaller tier.

        Args:
            comparison (ReplayComparison): The comparison of a trial with the baseline.
            baseline_tier (str): The tier every role runs on in the baseline.
        """
        self.comparison: ReplayComparison = comparison
        self.baseline_tier: str = baseline_tier

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_baseline(self, tiers: Dict[str, str]) -> None:
        """Check that every role of the baseline runs on the baseline tier.

        Args:
            tiers (Dict[str, str]): The tier of each role in the baseline run.

        Raises:
            ValueError: If there is no role, or a role runs on another tier.
        """
        if not tiers:
            raise ValueError("Invalid baseline: no role. It must give the tier of each role.")
        for role, tier in tiers.items():
            if tier != self.baseline_tier:
                raise ValueError(
                    f"Invalid baseline: role {role!r} runs on tier {tier!r}. "  # noqa: E501
                    f"Every role must run on {self.baseline_tier!r}."
                )

    def changed_role(self, baseline: Dict[str, str], trial: Dict[str, str]) -> str:
        """Give the one role whose tier the trial changes.

        Args:
            baseline (Dict[str, str]): The tier of each role in the baseline run.
            trial (Dict[str, str]): The tier of each role in the trial run.

        Returns:
            str: The role whose tier differs.

        Raises:
            ValueError: If the two runs do not hold the same roles, or not exactly one tier differs.
        """
        if baseline.keys() != trial.keys():
            raise ValueError("Invalid trial: the roles differ. It must hold the same roles as the baseline.")
        changed = [role for role, tier in baseline.items() if trial[role] != tier]
        if len(changed) != 1:
            raise ValueError(f"Invalid trial: {len(changed)} roles changed. Exactly one role must change at a time.")
        return changed[0]

    def kept(self, baseline: Sequence[MeasureSpread], trial: Sequence[MeasureSpread]) -> bool:
        """Say whether the smaller tier is kept.

        Args:
            baseline (Sequence[MeasureSpread]): The spreads of the baseline.
            trial (Sequence[MeasureSpread]): The spreads of the trial.

        Returns:
            bool: Whether no measure of any reference ticket is worse than the baseline beyond its spread.

        Raises:
            ValueError: If a side repeats a sample and measure, or the two sides do not hold the same ones.
        """
        return not any(delta.worse for delta in self.comparison.compare(baseline, trial))

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional, Union

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.progress.progress_format import ProgressFormat


class FactsFigures:
    """The small figures of a report: thousands of tokens, percentages, durations and sums.

    Attributes:
        progress_format (ProgressFormat): Writes the durations.
        logger (Logger): Logger instance.
    """

    def __init__(self, progress_format: Optional[ProgressFormat] = None, logger: Optional[Logger] = None) -> None:
        """Create the figures.

        Args:
            progress_format (Optional[ProgressFormat]): Writes the durations. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.progress_format = progress_format if progress_format else ProgressFormat()

    ############################
    # Publicly Exposed Methods #
    ############################

    def k(self, value: Union[int, float]) -> str:
        """Return a token count in thousands, or in millions from a million.

        Args:
            value (Union[int, float]): The count.

        Returns:
            str: ``12k`` or ``1.25M``.
        """
        return f"{value / 1_000_000:.2f}M" if value >= 1_000_000 else f"{int(value) // 1000}k"

    def pct(self, part: Union[int, float], whole: Union[int, float]) -> str:
        """Return a part of a whole as a whole percentage.

        Args:
            part (Union[int, float]): The part.
            whole (Union[int, float]): The whole.

        Returns:
            str: ``42 %``, or ``?`` when the whole is zero.
        """
        return f"{100 * part / whole:.0f} %" if whole else "?"

    def cache_ratio(self, used: Dict[str, int]) -> str:
        """Return the share of the prompt tokens read from the cache: cache read over input, cache write and cache read.

        Args:
            used (Dict[str, int]): The used.

        Returns:
            str: Share of the prompt tokens read from the cache: cache read over input, cache write and cache read.
        """
        self.logger.debug("Returning the share of the prompt tokens read from the cache.")
        prompt = used.get("in", 0) + used.get("cache_write", 0) + used.get("cache_read", 0)
        return self.pct(used.get("cache_read", 0), prompt)

    def minutes(self, value: Optional[int]) -> str:
        """Return a number of minutes as a duration, or ``not known`` (TKT-8).

        Args:
            value (Optional[int]): The minutes, or None when they are not known.

        Returns:
            str: The duration as ``span`` writes it, or ``not known``.
        """
        return "not known" if value is None else self.progress_format.span(value * 60)

    def total(self, rows: List[JsonTypes.Object], *path: str) -> int:
        """Return the sum over the tickets of the number at ``path`` of each one (a list counts its items).

        Args:
            rows (List[JsonTypes.Object]): The rows.
            path (str): The path.

        Returns:
            int: Sum over the tickets of the number at ``path`` of each one (a list counts its items).
        """
        self.logger.debug(
            "Returning the sum over the tickets of the number at ``path`` of each one (a list counts its items)."
        )
        found = 0
        for r in rows:
            value: JsonTypes.Value = r
            for name in path:
                value = value.get(name, 0) if isinstance(value, dict) else 0
            found += value if isinstance(value, int) else len(value) if isinstance(value, list) else 0
        return found

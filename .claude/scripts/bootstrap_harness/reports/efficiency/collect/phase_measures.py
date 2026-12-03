from __future__ import annotations

# Standard library imports
from datetime import datetime
from logging import Logger, getLogger
from typing import Dict, List, Optional, Tuple


class PhaseMeasures:
    """The sums and the chains of a phase: token totals, the critical path, the tickets in flight, the busy time.

    Attributes:
        logger (Logger): Logger instance.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def add(self, total: Dict[str, int], used: Dict[str, int]) -> None:
        """Add token counts to a running total, in place.

        Args:
            total (Dict[str, int]): The total, by kind of token.
            used (Dict[str, int]): The counts to add, by kind of token.
        """
        for name, amount in used.items():
            total[name] = total.get(name, 0) + amount

    def critical_path(
        self, members: List[str], deps: Dict[str, List[str]], weight: Dict[str, int]
    ) -> Tuple[List[str], int]:
        """Return the chain of the phase's tickets, along their prerequisites, with the most agent time, and that time.

        Args:
            members (List[str]): The members.
            deps (Dict[str, List[str]]): The deps.
            weight (Dict[str, int]): The weight.

        Returns:
            Tuple[List[str], int]: Chain of the phase's tickets, along their prerequisites, with the most agent time, and that time.
        """  # noqa: E501
        self.logger.debug("Returning the chain of the phase's tickets.")
        best: Dict[str, Tuple[int, List[str]]] = {}
        for ticket in members:
            before = [best[d] for d in deps.get(ticket, []) if d in best]
            longest = max(before, key=lambda item: item[0]) if before else (0, [])
            best[ticket] = (longest[0] + weight.get(ticket, 0), [*longest[1], ticket])
        if not best:
            return [], 0
        total, chain = max(best.values(), key=lambda item: item[0])
        return chain, total

    def most_at_once(self, spans: List[Tuple[datetime, datetime]]) -> int:
        """Return the most tickets in flight at the same moment, from their start and merge times.

        Args:
            spans (List[Tuple[datetime, datetime]]): The spans.

        Returns:
            int: Most tickets in flight at the same moment, from their start and merge times.
        """
        self.logger.debug("Returning the most tickets in flight at the same moment, from their start and merge times.")
        edges = sorted([(start, 1) for start, _ in spans] + [(end, -1) for _, end in spans])
        current = peak = 0
        for _, step in edges:
            current += step
            peak = max(peak, current)
        return peak

    def busy_seconds(self, spans: List[Tuple[datetime, datetime]]) -> int:
        """Return the seconds during which at least one of the spans runs: the union of the intervals.

        Args:
            spans (List[Tuple[datetime, datetime]]): The spans.

        Returns:
            int: Seconds during which at least one of the spans runs: the union of the intervals.
        """
        self.logger.debug(
            "Returning the seconds during which at least one of the spans runs: the union of the intervals."
        )
        total = 0
        reach: Optional[datetime] = None
        for start, end in sorted(spans):
            if reach is None or start > reach:
                total += int((end - start).total_seconds())
                reach = end
            elif end > reach:
                total += int((end - reach).total_seconds())
                reach = end
        return total

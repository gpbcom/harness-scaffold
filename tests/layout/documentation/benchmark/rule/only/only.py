from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.criterion import Criterion
from tests.layout.documentation.benchmark.rule.order.order import ScoreOrder


class OnlyClaim:
    """The rule of the claims that the engine alone does something (REQ-T11-10).

    Attributes:
        PATTERN (ClassVar[str]): The pattern of such a claim.
        order (ScoreOrder): The order of the scores.
    """

    PATTERN: ClassVar[str] = r"\bthe only tool read that\b"

    def __init__(self, order: Optional[ScoreOrder] = None) -> None:
        """Keep the order of the scores.

        Args:
            order (Optional[ScoreOrder]): The order of the scores, a new one when ``None``.
        """
        self.order = order if order else ScoreOrder()

    ############################
    # Internal Helpers Methods #
    ############################

    def _named(self, line: str, benchmark: Benchmark) -> List[Criterion]:
        """Find the criteria a line names by the longest words.

        Args:
            line (str): The line.
            benchmark (Benchmark): The benchmark.

        Returns:
            List[Criterion]: The criteria whose title or id is the longest one found, whole words only.
        """
        found = [
            (len(name), criterion)
            for criterion in benchmark.criteria
            for name in (criterion.title, criterion.id)
            if re.search(rf"(?<!\w){re.escape(name)}(?!\w)", line, re.IGNORECASE)
        ]
        longest = max((length for length, _ in found), default=0)
        return [criterion for length, criterion in found if length == longest]

    def _supported(self, line: str, benchmark: Benchmark) -> bool:
        """Tell whether the matrix supports the claim of a line.

        Args:
            line (str): The line.
            benchmark (Benchmark): The benchmark.

        Returns:
            bool: True when it names a criterion, not measured, that one contender alone tops.
        """
        named = self._named(line, benchmark)
        return bool(named) and all(
            criterion.head_to_head is None and len(self.order.top(benchmark, criterion.id)) == 1 for criterion in named
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def shared(self, text: str, benchmark: Benchmark) -> List[str]:
        """List the lines that claim what the matrix does not give to one contender alone.

        Args:
            text (str): The page.
            benchmark (Benchmark): The benchmark.

        Returns:
            List[str]: ``line <n>`` for each, counted from one.
        """
        return [
            f"line {number}"
            for number, line in enumerate(text.splitlines(), start=1)
            if re.search(self.PATTERN, line, re.IGNORECASE) and not self._supported(line, benchmark)
        ]

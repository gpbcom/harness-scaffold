from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark


class ScoreOrder:
    """The order of the score symbols of the benchmark (REQ-T11-10).

    Attributes:
        ORDER (ClassVar[Tuple[str, ...]]): The compared symbols, best first.
        NOT_COMPARED (ClassVar[Tuple[str, ...]]): The symbols that take no rank.
        SCORES (ClassVar[Tuple[str, ...]]): Every symbol a score may be.
    """

    ORDER: ClassVar[Tuple[str, ...]] = ("✅", "🔌", "🟡", "❌")
    NOT_COMPARED: ClassVar[Tuple[str, ...]] = ("❔", "➖")
    SCORES: ClassVar[Tuple[str, ...]] = ORDER + NOT_COMPARED

    ############################
    # Internal Helpers Methods #
    ############################

    def _ranks(self, benchmark: Benchmark, criterion: str) -> List[Tuple[str, Optional[int]]]:
        """Rank each scored contender on one criterion.

        Args:
            benchmark (Benchmark): The benchmark.
            criterion (str): The id of the criterion.

        Returns:
            List[Tuple[str, Optional[int]]]: The id and rank of each scored contender, in file order. The rank is
            ``None`` without a cell or with a score that is not compared.
        """
        ranks: List[Tuple[str, Optional[int]]] = []
        for contender in benchmark.scored():
            cell = benchmark.cell(contender.id, criterion)
            ranks.append((contender.id, self.rank(cell.score if cell else None)))
        return ranks

    ############################
    # Publicly Exposed Methods #
    ############################

    def rank(self, score: Optional[str]) -> Optional[int]:
        """Give the rank of a score.

        Args:
            score (Optional[str]): The symbol, ``None`` when there is no score.

        Returns:
            Optional[int]: Its index in ``ORDER``, ``None`` when it is not compared.

        Raises:
            ValueError: If the symbol is not in ``SCORES``.
        """
        if score is None or score in self.NOT_COMPARED:
            return None
        if score not in self.ORDER:
            raise ValueError(f"Invalid score: {score!r}. Must be one of {', '.join(self.SCORES)}.")
        return self.ORDER.index(score)

    def top(self, benchmark: Benchmark, criterion: str) -> List[str]:
        """List the contenders that hold the best compared score on a criterion.

        Args:
            benchmark (Benchmark): The benchmark.
            criterion (str): The id of the criterion.

        Returns:
            List[str]: Their ids, in file order, empty when no contender has a compared score.
        """
        ranks = self._ranks(benchmark, criterion)
        best = min((rank for _, rank in ranks if rank is not None), default=None)
        return [contender for contender, rank in ranks if rank is not None and rank == best]

    def above_engine(self, benchmark: Benchmark, criterion: str) -> List[str]:
        """List the contenders whose score ranks better than the engine's on a criterion.

        Args:
            benchmark (Benchmark): The benchmark.
            criterion (str): The id of the criterion.

        Returns:
            List[str]: Their ids, in file order. An engine without a compared score ranks below every compared score.
        """
        ranks = self._ranks(benchmark, criterion)
        engine = next((rank for contender, rank in ranks if contender == benchmark.engine), None)
        floor = len(self.ORDER) if engine is None else engine
        return [
            contender
            for contender, rank in ranks
            if contender != benchmark.engine and rank is not None and rank < floor
        ]

from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.section.need import Need
from tests.layout.documentation.benchmark.render.guide.guide import ToolGuide
from tests.layout.documentation.benchmark.rule.order.order import ScoreOrder


class FitLines:
    """The lines of "Where others are a better fit", rendered from the needs (REQ-T11-10).

    Attributes:
        NO_NEED (ClassVar[str]): What is said when there is no need.
        order (ScoreOrder): The order of the scores.
        guide (ToolGuide): Writes the link of each tool.
    """

    NO_NEED: ClassVar[str] = "No other tool fits better on a row compared."

    def __init__(self, order: Optional[ScoreOrder] = None, guide: Optional[ToolGuide] = None) -> None:
        """Create the renderer.

        Args:
            order (Optional[ScoreOrder]): The order of the scores, a new one when ``None``.
            guide (Optional[ToolGuide]): The guide of the tools, a new one when ``None``.
        """
        self.order = order if order else ScoreOrder()
        self.guide = guide if guide else ToolGuide()

    ############################
    # Internal Helpers Methods #
    ############################

    def _tools(self, benchmark: Benchmark, need: Need) -> str:
        """Write the tools of one need.

        Args:
            benchmark (Benchmark): The benchmark.
            need (Need): The need.

        Returns:
            str: The links of its tools, then of every other contender above the engine on one of its criteria.

        Raises:
            ValueError: If the need names an unknown contender.
        """
        above = {
            contender for criterion in need.criteria for contender in self.order.above_engine(benchmark, criterion)
        }
        added = [listed.id for listed in benchmark.contenders if listed.id in above and listed.id not in need.tools]
        links = [self.guide.link(benchmark, contender) for contender in [*need.tools, *added]]
        if len(links) < 2:
            return "".join(links)
        return f"{', '.join(links[:-1])} or {links[-1]}"

    def _rows(self, benchmark: Benchmark, need: Need) -> str:
        """Write the rows of the matrix that one need touches.

        Args:
            benchmark (Benchmark): The benchmark.
            need (Need): The need.

        Returns:
            str: The end of the line naming the titles of its criteria, empty when it names none.

        Raises:
            ValueError: If the need names an unknown criterion.
        """
        titles = {criterion.id: criterion.title for criterion in benchmark.criteria}
        unknown = [criterion for criterion in need.criteria if criterion not in titles]
        if unknown:
            raise ValueError(
                f"Invalid criterion: {unknown[0]!r}. "  # noqa: E501
                "Must be the id of a criterion of the benchmark."
            )
        if not need.criteria:
            return ""
        return f" Rows: {', '.join(self.guide.flat(titles[criterion]) for criterion in need.criteria)}."

    def _bullet(self, benchmark: Benchmark, need: Need) -> str:
        """Write the line of one need.

        Args:
            benchmark (Benchmark): The benchmark.
            need (Need): The need.

        Returns:
            str: The bullet line.

        Raises:
            ValueError: If the need names an unknown contender or criterion.
        """
        why = self.guide.flat(need.why).removesuffix(".")
        choice = f"Choose {self._tools(benchmark, need)} {why}."
        return f"- **{self.guide.flat(need.need)}.** {choice}{self._rows(benchmark, need)}"

    ############################
    # Publicly Exposed Methods #
    ############################

    def bullets(self, benchmark: Benchmark) -> str:
        """Write one line per need.

        Args:
            benchmark (Benchmark): The benchmark.

        Returns:
            str: The bullet lines in file order, or a sentence when there is no need.

        Raises:
            ValueError: If a need names an unknown contender or criterion.
        """
        if not benchmark.needs:
            return self.NO_NEED
        return "\n".join(self._bullet(benchmark, need) for need in benchmark.needs)

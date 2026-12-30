from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.criterion import Criterion
from tests.layout.documentation.benchmark.rule.order.order import ScoreOrder


class BetterFit:
    """The rule of the section "where others are a better fit" (REQ-T11-10).

    Attributes:
        LINES_MAX (ClassVar[int]): The most bullet lines the section may hold.
        BULLET (ClassVar[str]): The start of a bullet line.
        WEB_LINK (ClassVar[str]): The pattern of a Markdown link to a web address.
        order (ScoreOrder): The order of the scores.
    """

    LINES_MAX: ClassVar[int] = 15
    BULLET: ClassVar[str] = "- "
    WEB_LINK: ClassVar[str] = r"\]\(https?://[^)\s]+"

    def __init__(self, order: Optional[ScoreOrder] = None) -> None:
        """Keep the order of the scores.

        Args:
            order (Optional[ScoreOrder]): The order of the scores, a new one when ``None``.
        """
        self.order = order if order else ScoreOrder()

    ############################
    # Internal Helpers Methods #
    ############################

    def _covers(self, bullet: str, criterion: Criterion, names: List[str]) -> bool:
        """Tell whether a bullet line covers a criterion.

        Args:
            bullet (str): The bullet line.
            criterion (Criterion): The criterion.
            names (List[str]): The names of the contenders above the engine.

        Returns:
            bool: True when it holds the criterion, every name and a web link.
        """
        lowered = bullet.lower()
        return (
            (criterion.title.lower() in lowered or criterion.id.lower() in lowered)
            and all(name.lower() in lowered for name in names)
            and re.search(self.WEB_LINK, bullet) is not None
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def uncovered(self, section: str, benchmark: Benchmark) -> List[str]:
        """List what the section lacks, or holds in excess.

        Args:
            section (str): The text of the section.
            benchmark (Benchmark): The benchmark.

        Returns:
            List[str]: ``lines <count>`` when the section is too long, then the id of each criterion, not measured,
            on which a contender is above the engine and that no bullet line covers.
        """
        bullets = [line for line in section.splitlines() if line.startswith(self.BULLET)]
        problems = [f"lines {len(bullets)}"] if len(bullets) > self.LINES_MAX else []
        names = {contender.id: contender.name for contender in benchmark.contenders}
        for criterion in benchmark.criteria:
            if criterion.head_to_head is not None:
                continue
            above = [names[identifier] for identifier in self.order.above_engine(benchmark, criterion.id)]
            if above and not any(self._covers(bullet, criterion, above) for bullet in bullets):
                problems.append(criterion.id)
        return problems

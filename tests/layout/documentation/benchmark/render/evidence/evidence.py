from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional, Tuple

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.section.figure import Figure
from tests.layout.documentation.benchmark.render.guide.guide import ToolGuide
from tests.layout.documentation.benchmark.render.profile.profile import ToolProfile


class EvidenceTable:
    """The figures behind the design, rendered in Markdown (REQ-T11-10).

    Attributes:
        HEADER (ClassVar[Tuple[str, ...]]): The heading of each column.
        NO_FIGURE (ClassVar[str]): What is said when no figure is listed.
        guide (ToolGuide): Writes the table.
        profile (ToolProfile): Writes the citations of the sources.
    """

    HEADER: ClassVar[Tuple[str, ...]] = ("Figure", "Value", "Basis")
    NO_FIGURE: ClassVar[str] = "No figure is listed."

    def __init__(self, guide: Optional[ToolGuide] = None, profile: Optional[ToolProfile] = None) -> None:
        """Create the renderer.

        Args:
            guide (Optional[ToolGuide]): The guide of the tools, a new one when ``None``.
            profile (Optional[ToolProfile]): The renderer of the profiles, a new one when ``None``.
        """
        self.guide = guide if guide else ToolGuide()
        self.profile = profile if profile else ToolProfile()

    ############################
    # Internal Helpers Methods #
    ############################

    def _basis(self, figure: Figure) -> str:
        """Write what one figure rests on.

        Args:
            figure (Figure): The figure.

        Returns:
            str: Its basis, followed by its sources when it has some.
        """
        basis = self.guide.flat(figure.basis)
        return f"{basis} {self.profile.citations(figure.sources)}" if figure.sources else basis

    ############################
    # Publicly Exposed Methods #
    ############################

    def evidence(self, benchmark: Benchmark) -> str:
        """Write the table of the figures.

        Args:
            benchmark (Benchmark): The benchmark.

        Returns:
            str: One row per figure in file order, or a sentence when there is none.
        """
        if not benchmark.evidence:
            return self.NO_FIGURE
        rows = [[figure.label, figure.value, self._basis(figure)] for figure in benchmark.evidence]
        return self.guide.table(self.HEADER, rows)

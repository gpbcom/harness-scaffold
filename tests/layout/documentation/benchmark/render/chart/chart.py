from __future__ import annotations

# Standard library imports
import math
from typing import ClassVar, Dict, List, Optional
from xml.sax.saxutils import escape

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.render.bar.bar import ScoreBar
from tests.layout.documentation.benchmark.render.grid.grid import ScoreGrid
from tests.layout.documentation.benchmark.render.palette.palette import ScorePalette
from tests.layout.documentation.benchmark.render.table.table import BenchmarkTable
from tests.layout.documentation.benchmark.result.result import HeadToHeadResult


class BenchmarkChart:
    """The charts of the benchmark page, as SVG, one file per chart (REQ-T11-10, NFR-ACC-07).

    Attributes:
        GRID_PREFIX (ClassVar[str]): What the name of the grid of a group starts with.
        BAR_SCORE (ClassVar[str]): The score whose colours the bars of the head-to-head take.
        FONT_PX (ClassVar[int]): The size of every label of the head-to-head chart.
        MARGIN_PX (ClassVar[int]): The space around the drawing and between two things.
        LINE_PX (ClassVar[int]): The height of one line of the head-to-head chart.
        table (BenchmarkTable): The renderer whose measures and their words the head-to-head chart shares.
        palette (ScorePalette): The colours.
        grid (ScoreGrid): The renderer of the score grids.
        bar (ScoreBar): The renderer of the stacked bars.
    """

    GRID_PREFIX: ClassVar[str] = "grid-"
    BAR_SCORE: ClassVar[str] = "🔌"
    FONT_PX: ClassVar[int] = 16
    MARGIN_PX: ClassVar[int] = 8
    LINE_PX: ClassVar[int] = 28

    def __init__(
        self,
        table: Optional[BenchmarkTable] = None,
        palette: Optional[ScorePalette] = None,
        grid: Optional[ScoreGrid] = None,
        bar: Optional[ScoreBar] = None,
    ) -> None:
        """Create the renderer.

        Args:
            table (Optional[BenchmarkTable]): The renderer of the tables.
            palette (Optional[ScorePalette]): The colours.
            grid (Optional[ScoreGrid]): The renderer of the score grids.
            bar (Optional[ScoreBar]): The renderer of the stacked bars.
        """
        self.table = table if table else BenchmarkTable()
        self.palette = palette if palette else ScorePalette()
        self.grid = grid if grid else ScoreGrid(self.palette)
        self.bar = bar if bar else ScoreBar(self.palette)

    ############################
    # Internal Helpers Methods #
    ############################

    def _groups(self, chart: str, benchmark: Benchmark) -> List[str]:
        """List the groups that a chart of stacked bars counts.

        Args:
            chart (str): ``matrix`` or ``ambiguity``.
            benchmark (Benchmark): The benchmark.

        Returns:
            List[str]: The ids of the groups.
        """
        return benchmark.matrix_groups() if chart == "matrix" else benchmark.ambiguity_groups

    def _value(self, result: HeadToHeadResult, measure: str, contender: str) -> Optional[float]:
        """Read one measured value.

        Args:
            result (HeadToHeadResult): The result of the head-to-head.
            measure (str): The id of the measure.
            contender (str): The contender.

        Returns:
            Optional[float]: The value, ``None`` when it was not measured.
        """
        text = result.cell(measure, contender)
        return None if text is None or text == result.NOT_MEASURED else float(text)

    def _width(self, content: str) -> float:
        """Estimate the width of a label.

        Args:
            content (str): The words.

        Returns:
            float: The width.
        """
        return self.bar.layout.width_px(content, self.FONT_PX)

    def _text(self, left_px: float, line: int, content: str) -> str:
        """Write a text on one line of the head-to-head chart.

        Args:
            left_px (float): Where the text starts.
            line (int): The line, from 0.
            content (str): The words.

        Returns:
            str: The element.
        """
        middle_px = self.MARGIN_PX + line * self.LINE_PX + self.LINE_PX / 2
        baseline_px = middle_px + (self.bar.layout.ASCENT - self.bar.layout.DESCENT) * self.FONT_PX / 2
        return (
            f'<text x="{left_px:.2f}" y="{baseline_px:.2f}" font-size="{self.FONT_PX}" '
            f'fill="{self.palette.text()}">{escape(content)}</text>'
        )

    def _rect(self, left_px: float, line: int, width_px: float) -> str:
        """Write a bar on one line of the head-to-head chart.

        Args:
            left_px (float): Where the bar starts.
            line (int): The line, from 0.
            width_px (float): The length of the bar.

        Returns:
            str: The element.
        """
        top_px = self.MARGIN_PX + line * self.LINE_PX + (self.LINE_PX - self.bar.THICKNESS_PX) / 2
        return (
            f'<rect x="{left_px:.2f}" y="{top_px:.2f}" width="{width_px:.2f}" height="{self.bar.THICKNESS_PX}" '
            f'fill="{self.palette.fill(self.BAR_SCORE)}" stroke="{self.palette.stroke(self.BAR_SCORE)}"/>'
        )

    def _head_to_head_lines(self, result: HeadToHeadResult) -> List[List[str]]:
        """Draw the lines of the head-to-head chart, one group per measure.

        Args:
            result (HeadToHeadResult): The measured result of the head-to-head.

        Returns:
            List[List[str]]: The elements of each line.

        Notes:
            The column of the names is as wide as its widest label, and the longest bar is as long as a stacked bar.
        """
        left_px = max((self._width(name) for name in result.versions), default=0.0) + 2 * self.MARGIN_PX
        lines: List[List[str]] = []
        for measure in self.table.MEASURES:
            lines.append([self._text(self.MARGIN_PX, len(lines), self.table.MEASURE_LABELS[measure])])
            values = {contender: self._value(result, measure, contender) for contender in result.versions}
            longest = max((value for value in values.values() if value is not None), default=0.0)
            for contender, value in values.items():
                line = len(lines)
                elements = [self._text(self.MARGIN_PX, line, contender)]
                end_px = left_px
                text = result.NOT_MEASURED
                if value is not None:
                    width_px = value / longest * self.bar.BAR_PX if longest > 0 else 0.0
                    elements.append(self._rect(left_px, line, width_px))
                    end_px += width_px + self.MARGIN_PX
                    text = result.cell(measure, contender) or result.NOT_MEASURED
                lines.append([*elements, self._text(end_px, line, text)])
        return lines

    def _chart_width(self, result: HeadToHeadResult) -> int:
        """Measure the width that the head-to-head chart takes.

        Args:
            result (HeadToHeadResult): The measured result of the head-to-head.

        Returns:
            int: The width of its widest line, a longest bar and its value or the label of a measure.
        """
        texts = [
            result.cell(measure, contender) or result.NOT_MEASURED
            for measure in self.table.MEASURES
            for contender in result.versions
        ]
        names_px = max((self._width(name) for name in result.versions), default=0.0) + 2 * self.MARGIN_PX
        values_px = max((self._width(text) for text in [*texts, result.NOT_MEASURED]), default=0.0)
        rows_px = names_px + self.bar.BAR_PX + values_px + 2 * self.MARGIN_PX
        labels = [self.table.MEASURE_LABELS[measure] for measure in self.table.MEASURES]
        return math.ceil(max(rows_px, max(map(self._width, labels)) + 2 * self.MARGIN_PX))

    def _description(self, result: HeadToHeadResult) -> str:
        """Say the data of the head-to-head chart in words.

        Args:
            result (HeadToHeadResult): The measured result of the head-to-head.

        Returns:
            str: The description.
        """
        groups: List[str] = []
        for measure in self.table.MEASURES:
            values = ", ".join(
                f"{contender} {result.cell(measure, contender) or result.NOT_MEASURED}" for contender in result.versions
            )
            groups.append(f"{self.table.MEASURE_LABELS[measure]}: {values}")
        return "; ".join(groups) + "."

    def _head_to_head(self, title: str, result: HeadToHeadResult) -> str:
        """Draw the head-to-head chart on its own background.

        Args:
            title (str): The text alternative.
            result (HeadToHeadResult): The measured result of the head-to-head.

        Returns:
            str: The SVG, ending with a newline.
        """
        lines = self._head_to_head_lines(result)
        width_px = self._chart_width(result)
        height_px = len(lines) * self.LINE_PX + 2 * self.MARGIN_PX
        root = (
            '<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc" '
            f'width="{width_px}" height="{height_px}" viewBox="0 0 {width_px} {height_px}" '
            'font-family="sans-serif">'
        )
        elements = [
            root,
            f'<title id="title">{escape(title)}</title>',
            f'<desc id="desc">{escape(self._description(result))}</desc>',
            f'<rect x="0.5" y="0.5" width="{width_px - 1}" height="{height_px - 1}" rx="{self.palette.CORNER_PX}" '
            f'fill="{self.palette.background()}" stroke="{self.palette.border()}" stroke-width="1"/>',
            *(element for line in lines for element in line),
            "</svg>",
        ]
        return "\n".join(elements) + "\n"

    ############################
    # Publicly Exposed Methods #
    ############################

    def names(self, benchmark: Benchmark, result: HeadToHeadResult) -> List[str]:
        """List the charts of the page.

        Args:
            benchmark (Benchmark): The benchmark.
            result (HeadToHeadResult): The result of the head-to-head.

        Returns:
            List[str]: The names, the head-to-head chart only once it is measured.
        """
        names = ["matrix"]
        if benchmark.ambiguity_groups:
            names.append("ambiguity")
        shown = {criterion.group for criterion in benchmark.criteria if not criterion.head_to_head}
        names.extend(f"{self.GRID_PREFIX}{group}" for group in benchmark.groups if group in shown)
        if not result.pending():
            names.append("head-to-head")
        return names

    def title(self, chart: str, benchmark: Benchmark, result: HeadToHeadResult) -> str:
        """Give the text alternative of a chart.

        Args:
            chart (str): The chart.
            benchmark (Benchmark): The benchmark.
            result (HeadToHeadResult): The result of the head-to-head.

        Returns:
            str: One sentence.

        Raises:
            ValueError: If the chart is not one of ``names()``.
        """
        names = self.names(benchmark, result)
        if chart not in names:
            raise ValueError(
                f"Invalid chart: {chart!r}. "  # noqa: E501
                f"Must be one of {', '.join(names)}."
            )
        if chart.startswith(self.GRID_PREFIX):
            return self.grid.alternative(benchmark, chart.removeprefix(self.GRID_PREFIX))
        if chart == "head-to-head":
            return "Measures of each contender in the head-to-head, one group of bars per measure."
        return self.bar.caption(benchmark, self._groups(chart, benchmark))

    def svg(self, chart: str, benchmark: Benchmark, result: HeadToHeadResult) -> str:
        """Draw one chart.

        Args:
            chart (str): The chart.
            benchmark (Benchmark): The benchmark.
            result (HeadToHeadResult): The result of the head-to-head.

        Returns:
            str: The SVG, ending with a newline.

        Raises:
            ValueError: If the chart is not one of ``names()``.
        """
        title = self.title(chart, benchmark, result)
        if chart.startswith(self.GRID_PREFIX):
            return self.grid.draw(benchmark, chart.removeprefix(self.GRID_PREFIX))
        if chart == "head-to-head":
            return self._head_to_head(title, result)
        return self.bar.plot(benchmark, self._groups(chart, benchmark))

    def files(self, benchmark: Benchmark, result: HeadToHeadResult) -> Dict[str, str]:
        """Draw every chart.

        Args:
            benchmark (Benchmark): The benchmark.
            result (HeadToHeadResult): The result of the head-to-head.

        Returns:
            Dict[str, str]: The SVG of each file, by its path relative to the benchmark folder.
        """
        return {f"chart/{chart}.svg": self.svg(chart, benchmark, result) for chart in self.names(benchmark, result)}

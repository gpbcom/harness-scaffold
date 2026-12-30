from __future__ import annotations

# Standard library imports
import math
from typing import ClassVar, Dict, List, Optional, Tuple
from xml.sax.saxutils import escape

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.criterion import Criterion
from tests.layout.documentation.benchmark.render.label.label import LabelLayout
from tests.layout.documentation.benchmark.render.palette.palette import ScorePalette


class ScoreGrid:
    """The score grid of one group of criteria, as SVG (REQ-T11-10, NFR-ACC-07).

    Attributes:
        FONT_PX (ClassVar[int]): The size of every label.
        PADDING_PX (ClassVar[int]): The space around a label and around the drawing.
        CELL_PX_MIN (ClassVar[int]): The least width of the column of one criterion.
        LINES_MAX (ClassVar[int]): The most lines of a title or a name.
        LEGEND (ClassVar[Dict[str, str]]): The words of each symbol, in the order of the legend.
        UNSCORED (ClassVar[str]): The words of a criterion with no cell.
        UNSCORED_MARK (ClassVar[str]): The mark of a criterion with no cell.
        LINE_PX (ClassVar[int]): The height of one line of a label.
        SWATCH_PX (ClassVar[int]): The side of a swatch of the legend.
        palette (ScorePalette): The colours.
        layout (LabelLayout): The measure of the labels.

    Notes:
        - The image is laid out from its content, so that no label is cut, turned or overlaps another.
        - The tools are the rows, since there are far more of them than criteria in a group.
    """

    FONT_PX: ClassVar[int] = 16
    PADDING_PX: ClassVar[int] = 12
    CELL_PX_MIN: ClassVar[int] = 48
    LINES_MAX: ClassVar[int] = 2
    LEGEND: ClassVar[Dict[str, str]] = {
        "✅": "Deterministic or native",
        "🔌": "Through an extension",
        "🟡": "Prompt-only or partial",
        "❌": "None",
        "❔": "Unknown",
        "➖": "Not compared",
    }
    UNSCORED: ClassVar[str] = "Not scored"
    UNSCORED_MARK: ClassVar[str] = "·"
    LINE_PX: ClassVar[int] = 20
    SWATCH_PX: ClassVar[int] = 24

    def __init__(self, palette: Optional[ScorePalette] = None, layout: Optional[LabelLayout] = None) -> None:
        """Create the renderer.

        Args:
            palette (Optional[ScorePalette]): The colours.
            layout (Optional[LabelLayout]): The measure of the labels.
        """
        self.palette = palette if palette else ScorePalette()
        self.layout = layout if layout else LabelLayout()

    ############################
    # Internal Helpers Methods #
    ############################

    def _rows(self, benchmark: Benchmark, group: str) -> List[Criterion]:
        """List the criteria of a group that a grid shows.

        Args:
            benchmark (Benchmark): The benchmark.
            group (str): The id of the group.

        Returns:
            List[Criterion]: Its criteria, in file order.

        Raises:
            ValueError: If the group is unknown or the head-to-head measures its every criterion.
        """
        if group not in benchmark.groups:
            raise ValueError(
                f"Invalid group: {group!r}. "  # noqa: E501
                f"Must be one of {', '.join(benchmark.groups)}."
            )
        rows = [criterion for criterion in benchmark.criteria if criterion.group == group]
        if all(criterion.head_to_head for criterion in rows):
            raise ValueError(
                f"Invalid group: {group!r}. "  # noqa: E501
                "Must hold a criterion that the head-to-head does not measure."
            )
        return rows

    def _counted(self, count: int, one: str, many: str) -> str:
        """Write a number of things.

        Args:
            count (int): The number.
            one (str): The word for one thing.
            many (str): The word for several.

        Returns:
            str: The number and its word.
        """
        return f"{count} {one if count == 1 else many}"

    def _room(self, lines: List[str]) -> int:
        """Measure the width that lines and their padding take.

        Args:
            lines (List[str]): The lines.

        Returns:
            int: The width of the widest line plus the padding on both sides.
        """
        widest = max((self.layout.width_px(line, self.FONT_PX) for line in lines), default=0.0)
        return math.ceil(widest) + 2 * self.PADDING_PX

    def _text(self, x_px: float, middle_px: float, content: str, anchor: str = "start") -> str:
        """Write one label, centred on a height.

        Args:
            x_px (float): The horizontal position of the anchor.
            middle_px (float): The height of the middle of the line.
            content (str): The words.
            anchor (str): Which point of the text ``x_px`` is.

        Returns:
            str: The element.
        """
        baseline = middle_px + (self.layout.ASCENT - self.layout.DESCENT) * self.FONT_PX / 2
        return (
            f'<text x="{x_px:.2f}" y="{baseline:.2f}" text-anchor="{anchor}" font-size="{self.FONT_PX}" '
            f'fill="{self.palette.text()}">{escape(content)}</text>'
        )

    def _block(
        self, x_px: float, top_px: float, height_px: float, lines: List[str], anchor: str = "start"
    ) -> List[str]:
        """Write the lines of one label, centred in a height.

        Args:
            x_px (float): The horizontal position of the anchor.
            top_px (float): The top of the room.
            height_px (float): The height of the room.
            lines (List[str]): The lines.
            anchor (str): Which point of each line ``x_px`` is.

        Returns:
            List[str]: The elements.
        """
        first = top_px + (height_px - (len(lines) - 1) * self.LINE_PX) / 2
        return [self._text(x_px, first + index * self.LINE_PX, line, anchor) for index, line in enumerate(lines)]

    def _rect(self, x_px: float, y_px: float, width_px: float, height_px: float, score: Optional[str]) -> str:
        """Write a cell or a swatch in the colours of a score.

        Args:
            x_px (float): The left side.
            y_px (float): The top.
            width_px (float): The width.
            height_px (float): The height.
            score (Optional[str]): The symbol, ``None`` without a cell.

        Returns:
            str: The element.
        """
        return (
            f'<rect x="{x_px:.2f}" y="{y_px:.2f}" width="{width_px:.2f}" height="{height_px:.2f}" '
            f'fill="{self.palette.fill(score)}" stroke="{self.palette.stroke(score)}"/>'
        )

    def _legend(self, top_px: float, width_px: int) -> Tuple[List[str], float]:
        """Write the swatch and the words of each symbol, onto as many rows as the width needs.

        Args:
            top_px (float): Where the legend starts.
            width_px (int): The width of the image.

        Returns:
            Tuple[List[str], float]: The elements and where they end.
        """
        entries: List[Tuple[Optional[str], str]] = [*self.LEGEND.items(), (None, self.UNSCORED)]
        elements: List[str] = []
        left, top = float(self.PADDING_PX), top_px
        for score, words in entries:
            width = self.SWATCH_PX + self.PADDING_PX + self.layout.width_px(words, self.FONT_PX)
            if left > self.PADDING_PX and left + width > width_px - self.PADDING_PX:
                left, top = float(self.PADDING_PX), top + self.SWATCH_PX + self.PADDING_PX
            middle = top + self.SWATCH_PX / 2
            elements.append(self._rect(left, top, self.SWATCH_PX, self.SWATCH_PX, score))
            mark = self.UNSCORED_MARK if score is None else score
            elements.append(self._text(left + self.SWATCH_PX / 2, middle, mark, "middle"))
            elements.append(self._text(left + self.SWATCH_PX + self.PADDING_PX, middle, words))
            left += width + 2 * self.PADDING_PX
        return elements, top + self.SWATCH_PX

    def _description(self, benchmark: Benchmark, rows: List[Criterion]) -> str:
        """Say every value of a grid in words.

        Args:
            benchmark (Benchmark): The benchmark.
            rows (List[Criterion]): The criteria of the grid.

        Returns:
            str: One sentence per criterion, the score of each tool in it.
        """
        sentences: List[str] = []
        for criterion in rows:
            scores: List[str] = []
            for contender in benchmark.scored():
                cell = benchmark.cell(contender.id, criterion.id)
                scores.append(f"{contender.name} {cell.score if cell else self.UNSCORED}")
            sentences.append(f"{criterion.title}: {', '.join(scores)}.")
        return " ".join(sentences)

    ############################
    # Publicly Exposed Methods #
    ############################

    def alternative(self, benchmark: Benchmark, group: str) -> str:
        """Give the text alternative of the grid of a group.

        Args:
            benchmark (Benchmark): The benchmark.
            group (str): The id of the group.

        Returns:
            str: One sentence.

        Raises:
            ValueError: If the group is unknown or the head-to-head measures its every criterion.
        """
        tools = self._counted(len(benchmark.scored()), "tool", "tools")
        criteria = self._counted(len(self._rows(benchmark, group)), "criterion", "criteria")
        return (
            f"Score grid of the group {benchmark.groups[group]}, with {tools} as rows and {criteria} as columns, "
            "every cell of which the table below gives."
        )

    def draw(self, benchmark: Benchmark, group: str) -> str:
        """Draw the grid of a group.

        Args:
            benchmark (Benchmark): The benchmark.
            group (str): The id of the group.

        Returns:
            str: The SVG, ending with a newline.

        Raises:
            ValueError: If the group is unknown or the head-to-head measures its every criterion.
        """
        rows = self._rows(benchmark, group)
        tools = benchmark.scored()
        titles = [self.layout.wrap(row.title, self.FONT_PX, self.LINES_MAX) for row in rows]
        names = [self.layout.wrap(tool.name, self.FONT_PX, self.LINES_MAX) for tool in tools]
        label_px = self._room([line for lines in names for line in lines])
        columns = [max(self.CELL_PX_MIN, self._room(lines)) for lines in titles]
        legend_px = max(
            self.SWATCH_PX + self._room([words]) + self.PADDING_PX for words in [*self.LEGEND.values(), self.UNSCORED]
        )
        width = max(label_px + sum(columns) + self.PADDING_PX, legend_px)
        head_px = max(len(lines) for lines in titles) * self.LINE_PX + self.PADDING_PX
        elements: List[str] = []
        left = label_px
        for lines, column in zip(titles, columns, strict=True):
            elements.extend(self._block(left + column / 2, self.PADDING_PX, head_px, lines, "middle"))
            left += column
        top = self.PADDING_PX + head_px
        for tool, lines in zip(tools, names, strict=True):
            height = len(lines) * self.LINE_PX + self.PADDING_PX
            elements.extend(self._block(self.PADDING_PX, top, height, lines))
            left = label_px
            for criterion, column in zip(rows, columns, strict=True):
                cell = benchmark.cell(tool.id, criterion.id)
                score = cell.score if cell else None
                elements.append(self._rect(left + 1, top + 1, column - 2, height - 2, score))
                mark = self.UNSCORED_MARK if score is None else score
                elements.append(self._text(left + column / 2, top + height / 2, mark, "middle"))
                left += column
            top += height
        legend, bottom = self._legend(top + self.PADDING_PX, width)
        height_px = math.ceil(bottom) + self.PADDING_PX
        head = [
            '<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc" '
            f'width="{width}" height="{height_px}" viewBox="0 0 {width} {height_px}" font-family="sans-serif">',
            f'<title id="title">{escape(self.alternative(benchmark, group))}</title>',
            f'<desc id="desc">{escape(self._description(benchmark, rows))}</desc>',
            f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height_px - 1}" rx="{self.palette.CORNER_PX}" '
            f'fill="{self.palette.background()}" stroke="{self.palette.border()}" stroke-width="1"/>',
        ]
        return "\n".join([*head, *elements, *legend, "</svg>"]) + "\n"

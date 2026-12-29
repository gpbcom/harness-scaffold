from __future__ import annotations

# Standard library imports
import math
from typing import ClassVar, Dict, List, Optional, Tuple
from xml.sax.saxutils import escape

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.render.grid.grid import ScoreGrid
from tests.layout.documentation.benchmark.render.label.label import LabelLayout
from tests.layout.documentation.benchmark.render.palette.palette import ScorePalette
from tests.layout.documentation.benchmark.rule.order.order import ScoreOrder


class ScoreBar:
    """One stacked bar per scored tool, counting its scores over some groups, as SVG (REQ-T11-10, NFR-ACC-07).

    Attributes:
        FONT_PX (ClassVar[int]): The size of every label.
        BAR_PX (ClassVar[int]): The length of a bar whose every criterion counted is compared.
        PADDING_PX (ClassVar[int]): The space around a label and around the drawing.
        LINE_PX (ClassVar[int]): The height of one line of a label.
        LINES_MAX (ClassVar[int]): The most lines of a name.
        THICKNESS_PX (ClassVar[int]): The thickness of a bar.
        SWATCH_PX (ClassVar[int]): The side of a swatch of the legend.
        INSET_PX (ClassVar[int]): The room a count needs beside itself inside its segment.
        palette (ScorePalette): The colours.
        layout (LabelLayout): The measure of the labels.

    Notes:
        - The image is laid out from its content, so that no label is cut, turned or overlaps another.
    """

    FONT_PX: ClassVar[int] = 16
    BAR_PX: ClassVar[int] = 480
    PADDING_PX: ClassVar[int] = 12
    LINE_PX: ClassVar[int] = 20
    LINES_MAX: ClassVar[int] = 2
    THICKNESS_PX: ClassVar[int] = 24
    SWATCH_PX: ClassVar[int] = 24
    INSET_PX: ClassVar[int] = 8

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

    def _criteria(self, benchmark: Benchmark, groups: List[str]) -> List[str]:
        """List the criteria the bars count.

        Args:
            benchmark (Benchmark): The benchmark.
            groups (List[str]): The ids of the groups.

        Returns:
            List[str]: The ids of their criteria that the head-to-head does not measure, in file order.

        Raises:
            ValueError: If a group is unknown.
        """
        for group in groups:
            if group not in benchmark.groups:
                raise ValueError(
                    f"Invalid group: {group!r}. "  # noqa: E501
                    f"Must be one of {', '.join(benchmark.groups)}."
                )
        return [
            criterion.id for criterion in benchmark.criteria if criterion.group in groups and not criterion.head_to_head
        ]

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

    def _rect(self, x_px: float, y_px: float, width_px: float, height_px: float, symbol: str) -> str:
        """Write a segment or a swatch in the colours of a score.

        Args:
            x_px (float): The left side.
            y_px (float): The top.
            width_px (float): The width.
            height_px (float): The height.
            symbol (str): The symbol.

        Returns:
            str: The element.
        """
        return (
            f'<rect x="{x_px:.2f}" y="{y_px:.2f}" width="{width_px:.2f}" height="{height_px:.2f}" '
            f'fill="{self.palette.fill(symbol)}" stroke="{self.palette.stroke(symbol)}"/>'
        )

    def _legend(self, width_px: int) -> Tuple[List[str], float]:
        """Write the swatch and the words of each compared symbol, onto as many rows as the width needs.

        Args:
            width_px (int): The width of the image.

        Returns:
            Tuple[List[str], float]: The elements and where they end.
        """
        elements: List[str] = []
        left, top = float(self.PADDING_PX), float(self.PADDING_PX)
        for symbol in ScoreOrder.ORDER:
            words = f"{symbol} {ScoreGrid.LEGEND[symbol]}"
            width = self.SWATCH_PX + self.PADDING_PX + self.layout.width_px(words, self.FONT_PX)
            if left > self.PADDING_PX and left + width > width_px - self.PADDING_PX:
                left, top = float(self.PADDING_PX), top + self.SWATCH_PX + self.PADDING_PX
            elements.append(self._rect(left, top, self.SWATCH_PX, self.SWATCH_PX, symbol))
            elements.append(self._text(left + self.SWATCH_PX + self.PADDING_PX, top + self.SWATCH_PX / 2, words))
            left += width + 2 * self.PADDING_PX
        return elements, top + self.SWATCH_PX

    def _segments(self, counts: Dict[str, int], total: int, left_px: float, top_px: float) -> List[str]:
        """Write the segments of one bar, each with its count when it fits.

        Args:
            counts (Dict[str, int]): The count of each symbol, in the order of the segments.
            total (int): The number of criteria counted, which fills ``BAR_PX``.
            left_px (float): Where the bar starts.
            top_px (float): The top of the bar.

        Returns:
            List[str]: The elements.
        """
        elements: List[str] = []
        left = left_px
        for symbol, count in counts.items():
            if not count:
                continue
            width = count * self.BAR_PX / total
            elements.append(self._rect(left, top_px, width, self.THICKNESS_PX, symbol))
            if self.layout.width_px(str(count), self.FONT_PX) + self.INSET_PX <= width:
                elements.append(self._text(left + width / 2, top_px + self.THICKNESS_PX / 2, str(count), "middle"))
            left += width
        return elements

    def _label(self, counts: Dict[str, int], total: int) -> str:
        """Write every count of one tool.

        Args:
            counts (Dict[str, int]): The count of each symbol.
            total (int): The number of criteria counted.

        Returns:
            str: The count of each symbol and how many criteria were compared.
        """
        scores = [f"{symbol} {count}" for symbol, count in counts.items()]
        return " · ".join([*scores, f"{sum(counts.values())} of {total} compared"])

    ############################
    # Publicly Exposed Methods #
    ############################

    def counts(self, benchmark: Benchmark, contender: str, groups: List[str]) -> Dict[str, int]:
        """Count the compared scores of one contender over some groups.

        Args:
            benchmark (Benchmark): The benchmark.
            contender (str): The id of the contender.
            groups (List[str]): The ids of the groups.

        Returns:
            Dict[str, int]: The number of cells with each symbol of ``ScoreOrder.ORDER``, in that order.

        Raises:
            ValueError: If a group is unknown.
        """
        cells = [benchmark.cell(contender, criterion) for criterion in self._criteria(benchmark, groups)]
        scores = [cell.score for cell in cells if cell]
        return {symbol: scores.count(symbol) for symbol in ScoreOrder.ORDER}

    def order(self, benchmark: Benchmark, groups: List[str]) -> List[str]:
        """Sort the scored tools by their counts, best first.

        Args:
            benchmark (Benchmark): The benchmark.
            groups (List[str]): The ids of the groups.

        Returns:
            List[str]: Their ids, the most of each symbol but the last first, in turn.

        Raises:
            ValueError: If a group is unknown.

        Notes:
            - On a full tie the engine comes after the tools it ties with, and the others keep file order.
        """
        keys: Dict[str, Tuple[int, ...]] = {}
        for contender in benchmark.scored():
            counts = self.counts(benchmark, contender.id, groups)
            ranked = [-counts[symbol] for symbol in ScoreOrder.ORDER[:-1]]
            keys[contender.id] = (*ranked, int(contender.id == benchmark.engine))
        return sorted(keys, key=keys.__getitem__)

    def caption(self, benchmark: Benchmark, groups: List[str]) -> str:
        """Give the text alternative of the bars.

        Args:
            benchmark (Benchmark): The benchmark.
            groups (List[str]): The ids of the groups.

        Returns:
            str: One sentence.

        Raises:
            ValueError: If a group is unknown.
        """
        total = len(self._criteria(benchmark, groups))
        criteria = f"{total} {'criterion' if total == 1 else 'criteria'}"
        symbols = ", ".join(ScoreOrder.ORDER[:-1])
        return (
            f"How many of the {criteria} counted each scored tool scores {symbols} or {ScoreOrder.ORDER[-1]}, "
            f"as one stacked bar per tool, the bars sorted by their {ScoreOrder.ORDER[0]}."
        )

    def tally(self, benchmark: Benchmark, groups: List[str]) -> str:
        """Write the table the bars are drawn from.

        Args:
            benchmark (Benchmark): The benchmark.
            groups (List[str]): The ids of the groups.

        Returns:
            str: The Markdown table, with no trailing newline.

        Raises:
            ValueError: If a group is unknown.
        """
        total = len(self._criteria(benchmark, groups))
        header = ["Tool", *ScoreOrder.ORDER, "Compared"]
        rows = [header, ["---"] * len(header)]
        names = {contender.id: contender.name for contender in benchmark.scored()}
        for contender in self.order(benchmark, groups):
            counts = self.counts(benchmark, contender, groups)
            name = names[contender].replace("|", "\\|")
            rows.append([name, *(str(count) for count in counts.values()), f"{sum(counts.values())} of {total}"])
        return "\n".join(f"| {' | '.join(row)} |" for row in rows)

    def plot(self, benchmark: Benchmark, groups: List[str]) -> str:
        """Draw the bars.

        Args:
            benchmark (Benchmark): The benchmark.
            groups (List[str]): The ids of the groups.

        Returns:
            str: The SVG, ending with a newline.

        Raises:
            ValueError: If a group is unknown.
        """
        total = len(self._criteria(benchmark, groups))
        names = {contender.id: contender.name for contender in benchmark.scored()}
        tallies = [
            (names[contender], self.counts(benchmark, contender, groups)) for contender in self.order(benchmark, groups)
        ]
        wrapped = [self.layout.wrap(name, self.FONT_PX, self.LINES_MAX) for name, _ in tallies]
        labels = [self._label(counts, total) for _, counts in tallies]
        name_px = (
            math.ceil(
                max((self.layout.width_px(line, self.FONT_PX) for lines in wrapped for line in lines), default=0.0)
            )
            + 2 * self.PADDING_PX
        )
        label_px = math.ceil(max((self.layout.width_px(label, self.FONT_PX) for label in labels), default=0.0))
        legend_px = math.ceil(
            max(
                self.layout.width_px(f"{symbol} {ScoreGrid.LEGEND[symbol]}", self.FONT_PX)
                for symbol in ScoreOrder.ORDER
            )
        )
        width = max(
            name_px + self.BAR_PX + label_px + 2 * self.PADDING_PX,
            legend_px + self.SWATCH_PX + 3 * self.PADDING_PX,
        )
        legend, bottom = self._legend(width)
        top = bottom + self.PADDING_PX
        elements: List[str] = []
        values: List[str] = []
        for (name, counts), lines, label in zip(tallies, wrapped, labels, strict=True):
            height = max(self.THICKNESS_PX, len(lines) * self.LINE_PX) + self.PADDING_PX
            first = top + (height - (len(lines) - 1) * self.LINE_PX) / 2
            elements.extend(
                self._text(self.PADDING_PX, first + index * self.LINE_PX, line) for index, line in enumerate(lines)
            )
            elements.extend(self._segments(counts, max(total, 1), name_px, top + (height - self.THICKNESS_PX) / 2))
            elements.append(self._text(name_px + self.BAR_PX + self.PADDING_PX, top + height / 2, label))
            values.append(f"{name}: {label}.")
            top += height
        height_px = math.ceil(top) + self.PADDING_PX
        head = [
            '<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc" '
            f'width="{width}" height="{height_px}" viewBox="0 0 {width} {height_px}" font-family="sans-serif">',
            f'<title id="title">{escape(self.caption(benchmark, groups))}</title>',
            f'<desc id="desc">{escape(" ".join(values))}</desc>',
            f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height_px - 1}" rx="{self.palette.CORNER_PX}" '
            f'fill="{self.palette.background()}" stroke="{self.palette.border()}" stroke-width="1"/>',
        ]
        return "\n".join([*head, *legend, *elements, "</svg>"]) + "\n"

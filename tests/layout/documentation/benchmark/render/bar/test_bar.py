from __future__ import annotations

import itertools
import re
from datetime import date
from typing import Dict, List, Optional, Set, Tuple
from xml.etree import ElementTree

import pytest

from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.cell import Cell
from tests.layout.documentation.benchmark.data.contender import Contender
from tests.layout.documentation.benchmark.data.criterion import Criterion
from tests.layout.documentation.benchmark.render.bar.bar import ScoreBar
from tests.layout.documentation.benchmark.render.label.label import LabelLayout
from tests.layout.documentation.benchmark.render.palette.palette import ScorePalette
from tests.layout.documentation.benchmark.rule.order.order import ScoreOrder


class TestScoreBar:
    SVG = "{http://www.w3.org/2000/svg}"
    GROUPS = ["delivery", "quality"]
    NAMES = [
        "Harness-Scaffold",
        "Everything Claude Code (ECC)",
        "Claude Code native",
        "BMAD-METHOD",
        "OpenSpec",
        "GitHub Spec Kit",
        "Claude Task Master AI",
        "SuperClaude Framework",
        "Superpowers by obra",
        "Agent OS by Builder",
    ]
    UNKNOWN_TOOL = 9

    def _contender(self, identifier: str, name: str, scored: bool = True) -> Contender:
        return Contender(
            id=identifier,
            name=name,
            maker="A maker",
            version="1.0.0",
            summary="A summary.",
            scored=scored,
            sources=[],
        )

    def _cell(self, contender: str, criterion: str, score: str) -> Cell:
        return Cell(
            contender=contender,
            criterion=criterion,
            score=score,
            words="Some words.",
            sources=[],
            evidence=None,
            judgement=False,
            value=None,
        )

    def _criterion(self, identifier: str, group: str, measure: Optional[str] = None) -> Criterion:
        title = "Brownfield and reverse engineering"
        return Criterion(id=identifier, title=title, group=group, head_to_head=measure)

    def _build(self, contenders: List[Contender], criteria: List[Criterion], cells: List[Cell]) -> Benchmark:
        return Benchmark(
            date=date(2026, 12, 29),
            engine_version="1.0.0",
            engine=contenders[0].id,
            key_figures=["criteria"],
            groups={"delivery": "Delivery", "quality": "Quality", "other": "Other"},
            criteria=criteria,
            contenders=contenders,
            cells=cells,
            coming_next=[],
        )

    def _small(self) -> Benchmark:
        contenders = [
            self._contender("engine", "Harness-Scaffold"),
            self._contender("silent", "OpenSpec"),
            self._contender("ecc", "Everything Claude Code (ECC)"),
            self._contender("aider", "Aider", scored=False),
        ]
        criteria = [
            self._criterion("one", "delivery"),
            self._criterion("two", "delivery"),
            self._criterion("three", "delivery"),
            self._criterion("four", "quality"),
            self._criterion("tokens", "quality", "tokens"),
            self._criterion("aside", "other"),
        ]
        scores = {"engine": ["✅", "✅", "🔌", "❌", "✅", "✅"], "ecc": ["🟡", "❔", "➖", "🟡", "✅", "❌"]}
        cells = [
            self._cell(contender, criterion.id, score)
            for contender, row in scores.items()
            for criterion, score in zip(criteria, row, strict=True)
        ]
        cells.append(self._cell("silent", "one", "❔"))
        return self._build(contenders, criteria, cells)

    def _large(self) -> Benchmark:
        contenders = [self._contender(f"tool-{index}", name) for index, name in enumerate(self.NAMES)]
        criteria = [self._criterion(f"criterion-{index}", "delivery") for index in range(8)]
        criteria += [self._criterion(f"criterion-{index}", "quality") for index in range(8, 10)]
        criteria.append(self._criterion("tokens", "quality", "tokens"))
        cells = [
            self._cell(contender.id, criterion.id, self._score(column, row))
            for column, contender in enumerate(contenders)
            for row, criterion in enumerate(criteria)
            if (column, row) != (0, 2)
        ]
        return self._build(contenders, criteria, cells)

    def _score(self, column: int, row: int) -> str:
        if column == self.UNKNOWN_TOOL:
            return "❔"
        return ScoreOrder.SCORES[(row * (1 + column % 3) + column) % len(ScoreOrder.SCORES)]

    def _ranked(self, scores: Dict[str, str]) -> Benchmark:
        contenders = [self._contender(identifier, identifier.title()) for identifier in scores]
        contenders.append(self._contender("unscored", "Unscored", scored=False))
        length = max(len(row) for row in scores.values())
        criteria = [self._criterion(f"criterion-{index}", "delivery") for index in range(length)]
        cells = [
            self._cell(contender, criteria[index].id, score)
            for contender, row in scores.items()
            for index, score in enumerate(row)
        ]
        return self._build(contenders, criteria, cells)

    def _tallies(self) -> List[Tuple[str, Dict[str, int]]]:
        benchmark = self._large()
        counted = [criterion.id for criterion in benchmark.criteria if criterion.head_to_head is None]
        tallies = []
        for contender in benchmark.scored():
            cells = [benchmark.cell(contender.id, criterion) for criterion in counted]
            scores = [cell.score for cell in cells if cell is not None]
            counts = {symbol: scores.count(symbol) for symbol in ScoreOrder.ORDER}
            tallies.append((contender.id == benchmark.engine, contender.name, counts))
        tallies.sort(key=lambda entry: (-entry[2]["✅"], -entry[2]["🔌"], -entry[2]["🟡"], entry[0]))
        return [(name, counts) for _, name, counts in tallies]

    def _plot(self) -> ElementTree.Element:
        return ElementTree.fromstring(ScoreBar().plot(self._large(), self.GROUPS))

    def _texts(self, root: ElementTree.Element) -> List[ElementTree.Element]:
        return list(root.iter(f"{self.SVG}text"))

    def _content(self, element: ElementTree.Element) -> str:
        return "".join(element.itertext())

    def _number(self, element: ElementTree.Element, name: str) -> float:
        return float(element.get(name, "0"))

    def _rects(self, root: ElementTree.Element) -> List[ElementTree.Element]:
        found = list(root.iter(f"{self.SVG}rect"))[1:]
        return sorted(found, key=lambda rect: (self._number(rect, "y"), self._number(rect, "x")))

    def _swatches(self, root: ElementTree.Element) -> List[ElementTree.Element]:
        return self._rects(root)[: len(ScoreOrder.ORDER)]

    def _bars(self, root: ElementTree.Element) -> List[List[ElementTree.Element]]:
        rects = self._rects(root)[len(ScoreOrder.ORDER) :]
        heights = sorted({self._number(rect, "y") for rect in rects})
        return [[rect for rect in rects if self._number(rect, "y") == height] for height in heights]

    def _start(self, root: ElementTree.Element) -> float:
        return min(self._number(rect, "x") for bar in self._bars(root) for rect in bar)

    def _legend_end(self, root: ElementTree.Element) -> float:
        return max(self._number(rect, "y") + self._number(rect, "height") for rect in self._swatches(root))

    def _box(self, element: ElementTree.Element) -> Tuple[float, float, float, float]:
        return LabelLayout().box(
            self._number(element, "x"),
            self._number(element, "y"),
            self._content(element),
            int(element.get("font-size", "0")),
            element.get("text-anchor", "start"),
            0.0,
        )

    def _held(self, root: ElementTree.Element, rect: ElementTree.Element) -> List[ElementTree.Element]:
        left, top = self._number(rect, "x"), self._number(rect, "y")
        right, bottom = left + self._number(rect, "width"), top + self._number(rect, "height")
        held = []
        for text in self._texts(root):
            first, upper, last, lower = self._box(text)
            if left <= (first + last) / 2 <= right and top <= (upper + lower) / 2 <= bottom:
                held.append(text)
        return held

    def _view(self, root: ElementTree.Element) -> Tuple[float, float]:
        left, top, width, height = (float(value) for value in root.get("viewBox", "").split())
        assert (left, top) == (0.0, 0.0)
        return width, height

    def _ratio(self, first: str, second: str) -> float:
        luminances: List[float] = []
        for colour in (first, second):
            shares = [int(colour[start : start + 2], 16) / 255 for start in (1, 3, 5)]
            red, green, blue = [
                share / 12.92 if share <= 0.04045 else ((share + 0.055) / 1.055) ** 2.4 for share in shares
            ]
            luminances.append(0.2126 * red + 0.7152 * green + 0.0722 * blue)
        darker, lighter = sorted(luminances)
        return (lighter + 0.05) / (darker + 0.05)

    def _colours(self) -> Set[str]:
        palette = ScorePalette()
        scores: List[Optional[str]] = [*ScoreOrder.SCORES, None]
        colours = {palette.text(), palette.background(), palette.border(), "none"}
        for score in scores:
            colours |= {palette.fill(score), palette.stroke(score)}
        return colours

    def test_the_font_size_the_bar_length_and_the_padding_are_fixed(self) -> None:
        assert (ScoreBar.FONT_PX, ScoreBar.BAR_PX, ScoreBar.PADDING_PX) == (16, 480, 12)

    @pytest.mark.parametrize(
        ("contender", "groups", "expected"),
        [
            ("engine", ["delivery", "quality"], (2, 1, 0, 1)),
            ("engine", ["delivery"], (2, 1, 0, 0)),
            ("engine", ["other"], (1, 0, 0, 0)),
            ("ecc", ["delivery", "quality"], (0, 0, 2, 0)),
            ("silent", ["delivery", "quality"], (0, 0, 0, 0)),
        ],
    )
    def test_the_counts_leave_out_measured_and_uncompared_scores(
        self, contender: str, groups: List[str], expected: Tuple[int, int, int, int]
    ) -> None:
        counts = ScoreBar().counts(self._small(), contender, groups)
        assert list(counts.items()) == list(zip(ScoreOrder.ORDER, expected, strict=True))

    @pytest.mark.parametrize(
        ("scores", "expected"),
        [
            ({"engine": "❌❌", "one": "✅❌", "two": "✅✅"}, ["two", "one", "engine"]),
            ({"engine": "❌❌", "one": "✅❌", "two": "✅🔌"}, ["two", "one", "engine"]),
            ({"engine": "❌❌", "one": "🔌❌", "two": "🔌🟡"}, ["two", "one", "engine"]),
            ({"engine": "❌❌❌", "one": "🔌🔌🔌", "two": "✅❌❌"}, ["two", "one", "engine"]),
            ({"engine": "✅✅", "one": "✅❌", "two": "🔌🔌"}, ["engine", "one", "two"]),
            ({"engine": "✅❌", "one": "✅❌"}, ["one", "engine"]),
            ({"engine": "✅", "one": "❌", "two": "✅", "three": "✅"}, ["two", "three", "engine", "one"]),
            ({"engine": "❌❌", "one": "✅❌", "two": "✅❔"}, ["one", "two", "engine"]),
        ],
        ids=[
            "most-first",
            "then-extension",
            "then-partial",
            "first-symbol-outweighs-the-next",
            "leading-engine-first",
            "tied-engine-after",
            "engine-after-every-tie",
            "none-scores-keep-file-order",
        ],
    )
    def test_the_tools_are_sorted_by_their_scores_and_the_engine_loses_a_tie(
        self, scores: Dict[str, str], expected: List[str]
    ) -> None:
        assert ScoreBar().order(self._ranked(scores), ["delivery"]) == expected

    def test_the_tally_is_the_markdown_table_of_every_scored_tool_in_order(self) -> None:
        assert ScoreBar().tally(self._small(), self.GROUPS) == "\n".join(
            [
                "| Tool | ✅ | 🔌 | 🟡 | ❌ | Compared |",
                "| --- | --- | --- | --- | --- | --- |",
                "| Harness-Scaffold | 2 | 1 | 0 | 1 | 4 of 4 |",
                "| Everything Claude Code (ECC) | 0 | 0 | 2 | 0 | 2 of 4 |",
                "| OpenSpec | 0 | 0 | 0 | 0 | 0 of 4 |",
            ]
        )

    def test_the_caption_names_the_symbols_the_number_of_criteria_counted_and_the_sorting(self) -> None:
        caption = ScoreBar().caption(self._small(), self.GROUPS)
        assert all(symbol in caption for symbol in ScoreOrder.ORDER)
        assert re.search(r"\b(4|four) criteria\b", caption)
        assert "sorted" in caption
        assert caption.endswith(".")
        assert ". " not in caption

    def test_the_root_is_a_labelled_image_as_large_as_its_view_box(self) -> None:
        root = self._plot()
        width, height = self._view(root)
        assert root.tag == f"{self.SVG}svg"
        assert width > 0
        assert height > 0
        assert root.get("viewBox") == f"0 0 {root.get('width')} {root.get('height')}"
        assert root.get("role") == "img"
        assert root.get("aria-labelledby") == "title desc"
        assert root.get("font-family") == "sans-serif"
        assert [(child.tag, child.get("id")) for child in list(root)[:2]] == [
            (f"{self.SVG}title", "title"),
            (f"{self.SVG}desc", "desc"),
        ]

    def test_a_tool_with_a_longer_name_makes_a_wider_image(self) -> None:
        short = {"engine": "✅", "one": "❌"}
        long = {**short, "extraordinarilylongtoolnamewithoutanyspaceatall": "❌"}
        widths = [
            self._view(ElementTree.fromstring(ScoreBar().plot(self._ranked(scores), ["delivery"])))[0]
            for scores in (short, long)
        ]
        assert widths[1] > widths[0]

    def test_an_opaque_background_covering_the_image_is_drawn_first(self) -> None:
        palette = ScorePalette()
        root = self._plot()
        width, height = self._view(root)
        background = list(root)[2]
        left, top = self._number(background, "x"), self._number(background, "y")
        assert background.tag == f"{self.SVG}rect"
        assert 0 <= left <= 1
        assert 0 <= top <= 1
        assert width - 1 <= left + self._number(background, "width") <= width
        assert height - 1 <= top + self._number(background, "height") <= height
        assert (background.get("fill"), background.get("stroke")) == (palette.background(), palette.border())
        assert (background.get("rx"), background.get("stroke-width")) == (str(ScorePalette.CORNER_PX), "1")
        assert all(background.get(name) is None for name in ("opacity", "fill-opacity", "stroke-opacity"))

    def test_the_title_is_the_caption_and_the_description_lists_the_tools(self) -> None:
        root = self._plot()
        assert root.findtext(f"{self.SVG}title") == ScoreBar().caption(self._large(), self.GROUPS)
        description = root.findtext(f"{self.SVG}desc", "")
        assert all(name in description for name in self.NAMES)

    def test_the_legend_shows_the_four_compared_scores_above_the_bars(self) -> None:
        palette = ScorePalette()
        root = self._plot()
        assert [(rect.get("fill"), rect.get("stroke")) for rect in self._swatches(root)] == [
            (palette.fill(symbol), palette.stroke(symbol)) for symbol in ScoreOrder.ORDER
        ]
        first_bar = self._number(self._bars(root)[0][0], "y")
        assert self._legend_end(root) <= first_bar
        above = "".join(
            "".join(self._content(text).split()) for text in self._texts(root) if self._box(text)[3] <= first_bar
        )
        words = ["Deterministic or native", "Through an extension", "Prompt-only or partial", "None"]
        assert all("".join(value.split()) in above for value in words)

    def test_each_bar_stacks_its_counts_in_order_in_the_colours_of_their_scores(self) -> None:
        palette = ScorePalette()
        bars = self._bars(self._plot())
        expected = [
            [palette.fill(symbol) for symbol, count in counts.items() if count]
            for _, counts in self._tallies()
            if any(counts.values())
        ]
        assert [[rect.get("fill") for rect in bar] for bar in bars] == expected

    def test_every_segment_is_as_wide_as_its_count_on_one_scale(self) -> None:
        bars = self._bars(self._plot())
        counted = [[count for count in counts.values() if count] for _, counts in self._tallies()]
        counted = [counts for counts in counted if counts]
        for bar, counts in zip(bars, counted, strict=True):
            widths = [self._number(rect, "width") for rect in bar]
            assert widths == pytest.approx([ScoreBar.BAR_PX * count / 10 for count in counts], abs=1)

    def test_every_segment_wide_enough_holds_its_count_centred(self) -> None:
        root = self._plot()
        counted = [count for _, counts in self._tallies() for count in counts.values() if count]
        segments = [rect for bar in self._bars(root) for rect in bar]
        for rect, count in zip(segments, counted, strict=True):
            held = self._held(root, rect)
            assert [self._content(text) for text in held] == [str(count)]
            assert held[0].get("text-anchor") == "middle"
            centre = self._number(rect, "x") + self._number(rect, "width") / 2
            assert self._number(held[0], "x") == pytest.approx(centre, abs=1)

    def test_a_segment_too_narrow_for_its_count_holds_no_text(self) -> None:
        benchmark = self._ranked({"engine": "✅" + "❌" * 39})
        root = ElementTree.fromstring(ScoreBar().plot(benchmark, ["delivery"]))
        narrow, wide = self._bars(root)[0]
        assert self._number(narrow, "width") == pytest.approx(ScoreBar.BAR_PX / 40, abs=1)
        assert self._held(root, narrow) == []
        assert [self._content(text) for text in self._held(root, wide)] == ["39"]

    def test_the_segments_of_every_bar_follow_each_other_from_one_start(self) -> None:
        root = self._plot()
        start = self._start(root)
        for bar in self._bars(root):
            assert self._number(bar[0], "x") == pytest.approx(start, abs=1)
            for before, after in itertools.pairwise(bar):
                assert self._number(after, "x") >= self._number(before, "x") + self._number(before, "width") - 1

    def test_every_tool_is_named_left_of_its_bar_in_the_sorted_order(self) -> None:
        root = self._plot()
        start = self._start(root)
        legend_end = self._legend_end(root)
        left = [
            text for text in self._texts(root) if self._box(text)[2] <= start and self._number(text, "y") > legend_end
        ]
        left.sort(key=lambda text: (self._number(text, "y"), self._number(text, "x")))
        drawn = "".join("".join(self._content(text).split()) for text in left)
        assert drawn == "".join("".join(name.split()) for name, _ in self._tallies())

    def test_every_tool_has_every_count_written_right_of_its_bar(self) -> None:
        root = self._plot()
        labels = [text for text in self._texts(root) if self._content(text).endswith("compared")]
        labels.sort(key=lambda text: self._number(text, "y"))
        tallies = [counts for _, counts in self._tallies()]
        assert [self._content(text) for text in labels] == [
            f"✅ {counts['✅']} · 🔌 {counts['🔌']} · 🟡 {counts['🟡']} · ❌ {counts['❌']} · "
            f"{sum(counts.values())} of 10 compared"
            for counts in tallies
        ]
        drawn = [label for label, counts in zip(labels, tallies, strict=True) if any(counts.values())]
        for label, bar in zip(drawn, self._bars(root), strict=True):
            left, top, _, bottom = self._box(label)
            assert left >= self._number(bar[-1], "x") + self._number(bar[-1], "width")
            assert top < self._number(bar[0], "y") + self._number(bar[0], "height")
            assert bottom > self._number(bar[0], "y")

    def test_every_text_is_large_and_readable_on_the_background_and_none_is_turned(self) -> None:
        palette = ScorePalette()
        root = self._plot()
        texts = self._texts(root)
        assert texts
        assert {text.get("font-size") for text in texts} == {str(ScoreBar.FONT_PX)}
        assert all(int(text.get("font-size", "0")) >= LabelLayout.SIZE_PX_MIN for text in texts)
        assert {text.get("fill") for text in texts} == {palette.text()}
        assert all(self._ratio(text.get("fill", ""), palette.background()) >= 4.5 for text in texts)
        assert all(len(text) == 0 for text in texts)
        assert all(element.get("transform") is None for element in root.iter())

    def test_no_label_leaves_the_image_or_overlaps_another(self) -> None:
        root = self._plot()
        width, height = self._view(root)
        boxes = [(self._content(text), self._box(text)) for text in self._texts(root)]
        outside = [
            content
            for content, (left, top, right, bottom) in boxes
            if left < 0 or top < 0 or right > width or bottom > height
        ]
        layout = LabelLayout()
        overlapping = [
            (first, second)
            for index, (first, first_box) in enumerate(boxes)
            for second, second_box in boxes[index + 1 :]
            if layout.overlap(first_box, second_box)
        ]
        assert outside == []
        assert overlapping == []

    def test_every_colour_is_one_of_the_palette(self) -> None:
        elements = list(self._plot().iter())
        used = {element.get(name) for element in elements for name in ("fill", "stroke")} - {None}
        assert used <= self._colours()
        assert all(element.get("style") is None for element in elements)
        assert all(element.tag != f"{self.SVG}style" for element in elements)

    def test_there_is_no_script_link_or_date(self) -> None:
        text = ScoreBar().plot(self._large(), self.GROUPS)
        root = ElementTree.fromstring(text)
        assert all(element.tag != f"{self.SVG}script" for element in root.iter())
        assert all(not name.endswith("href") for element in root.iter() for name in element.attrib)
        assert not re.search(r"\d{4}-\d{2}-\d{2}", text)

    def test_the_same_input_gives_the_same_bytes_with_line_feeds_only(self) -> None:
        first = ScoreBar().plot(self._large(), self.GROUPS)
        second = ScoreBar().plot(self._large(), self.GROUPS)
        assert first.encode("utf-8") == second.encode("utf-8")
        assert first.endswith("\n")
        assert "\r" not in first

    def test_an_unknown_group_is_refused(self) -> None:
        with pytest.raises(ValueError, match="nowhere"):
            ScoreBar().plot(self._large(), ["delivery", "nowhere"])

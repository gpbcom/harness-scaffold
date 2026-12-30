from __future__ import annotations

import itertools
import re
from datetime import date
from typing import List, Optional, Set, Tuple
from xml.etree import ElementTree

import pytest

from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.cell import Cell
from tests.layout.documentation.benchmark.data.contender import Contender
from tests.layout.documentation.benchmark.data.criterion import Criterion
from tests.layout.documentation.benchmark.render.grid.grid import ScoreGrid
from tests.layout.documentation.benchmark.render.label.label import LabelLayout
from tests.layout.documentation.benchmark.render.palette.palette import ScorePalette
from tests.layout.documentation.benchmark.rule.order.order import ScoreOrder


class TestScoreGrid:
    SVG = "{http://www.w3.org/2000/svg}"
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
    TITLES = [
        "Brownfield and reverse engineering",
        "Meaning kept consistent everywhere",
        "Decisions traced to specifications",
        "A person approves the plan up front",
        "Tests written before implementation",
        "One commit per ticket with evidence",
        "Parallel agents in isolated worktrees",
        "Rules enforced by hooks and by CI",
    ]
    ABSENT = (0, 2)

    def _benchmark(self, names: Optional[List[str]] = None) -> Benchmark:
        names = self.NAMES if names is None else names
        contenders = [
            Contender(
                id=f"tool-{index}",
                name=name,
                maker="A maker",
                version="1.0.0",
                summary="A summary.",
                scored=True,
                sources=[],
            )
            for index, name in enumerate(names)
        ]
        contenders.append(
            Contender(
                id="unscored",
                name="Unscored Companion",
                maker="A maker",
                version="1.0.0",
                summary="A summary.",
                scored=False,
                sources=[],
            )
        )
        criteria = [
            Criterion(id=f"criterion-{index}", title=title, group="delivery", head_to_head=None)
            for index, title in enumerate(self.TITLES)
        ]
        criteria.append(Criterion(id="token-use", title="Tokens used", group="measured", head_to_head="tokens"))
        cells = [
            Cell(
                contender=f"tool-{column}",
                criterion=f"criterion-{row}",
                score=self._score(row, column),
                words="Some words.",
                sources=[],
                evidence=None,
                judgement=False,
                value=None,
            )
            for row in range(len(self.TITLES))
            for column in range(len(names))
            if (column, row) != self.ABSENT
        ]
        return Benchmark(
            date=date(2026, 12, 29),
            engine_version="1.0.0",
            engine="tool-0",
            key_figures=["criteria"],
            groups={"delivery": "Delivery and its gates", "measured": "Measured by the head-to-head"},
            criteria=criteria,
            contenders=contenders,
            cells=cells,
            coming_next=[],
        )

    def _score(self, row: int, column: int) -> str:
        return ScoreOrder.SCORES[(row + column) % len(ScoreOrder.SCORES)]

    def _expected(self, row: int, column: int) -> Optional[str]:
        return None if (column, row) == self.ABSENT else self._score(row, column)

    def _draw(self, names: Optional[List[str]] = None) -> ElementTree.Element:
        return ElementTree.fromstring(ScoreGrid().draw(self._benchmark(names), "delivery"))

    def _texts(self, root: ElementTree.Element) -> List[ElementTree.Element]:
        return list(root.iter(f"{self.SVG}text"))

    def _content(self, element: ElementTree.Element) -> str:
        return "".join(element.itertext())

    def _packed(self, value: str) -> str:
        return "".join(value.split())

    def _number(self, element: ElementTree.Element, name: str) -> float:
        return float(element.get(name, "0"))

    def _rects(self, root: ElementTree.Element) -> List[ElementTree.Element]:
        found = list(root.iter(f"{self.SVG}rect"))[1:]
        return sorted(found, key=lambda rect: (self._number(rect, "y"), self._number(rect, "x")))

    def _cells(self, root: ElementTree.Element) -> List[List[ElementTree.Element]]:
        rects = self._rects(root)
        width = len(self.TITLES)
        return [rects[row * width : (row + 1) * width] for row in range(len(self.NAMES))]

    def _swatches(self, root: ElementTree.Element) -> List[ElementTree.Element]:
        return self._rects(root)[len(self.TITLES) * len(self.NAMES) :]

    def _inside(self, rect: ElementTree.Element, text: ElementTree.Element) -> bool:
        left, top = self._number(rect, "x"), self._number(rect, "y")
        right, bottom = left + self._number(rect, "width"), top + self._number(rect, "height")
        return left <= self._number(text, "x") <= right and top <= self._number(text, "y") <= bottom

    def _box(self, element: ElementTree.Element) -> Tuple[float, float, float, float]:
        return LabelLayout().box(
            self._number(element, "x"),
            self._number(element, "y"),
            self._content(element),
            int(element.get("font-size", "0")),
            element.get("text-anchor", "start"),
            0.0,
        )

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

    def test_the_sizes_and_the_legend_words_are_fixed(self) -> None:
        legend = {
            "✅": "Deterministic or native",
            "🔌": "Through an extension",
            "🟡": "Prompt-only or partial",
            "❌": "None",
            "❔": "Unknown",
            "➖": "Not compared",
        }
        sizes = (ScoreGrid.FONT_PX, ScoreGrid.PADDING_PX, ScoreGrid.CELL_PX_MIN, ScoreGrid.LINES_MAX)
        assert sizes == (16, 12, 48, 2)
        assert (ScoreGrid.UNSCORED, ScoreGrid.UNSCORED_MARK) == ("Not scored", "·")
        assert list(ScoreGrid.LEGEND.items()) == list(legend.items())

    def test_the_root_is_a_labelled_image_as_large_as_its_view_box(self) -> None:
        root = self._draw()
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

    def test_more_tools_make_a_taller_image_of_the_same_width(self) -> None:
        more = [*self.NAMES, "Kiro by Amazon Web", "Aider Chat Assistant"]
        width, height = self._view(self._draw())
        assert self._view(self._draw(more))[0] == width
        assert self._view(self._draw(more))[1] > height

    def test_an_opaque_background_covering_the_image_is_drawn_first(self) -> None:
        palette = ScorePalette()
        root = self._draw()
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

    def test_the_title_is_the_text_alternative(self) -> None:
        root = self._draw()
        assert root.findtext(f"{self.SVG}title") == ScoreGrid().alternative(self._benchmark(), "delivery")

    def test_the_alternative_names_the_group_its_sizes_and_the_table_below(self) -> None:
        sentence = ScoreGrid().alternative(self._benchmark(), "delivery")
        assert "10 tools as rows and 8 criteria as columns" in sentence
        assert "Delivery and its gates" in sentence
        assert re.search(r"\b(8|eight)\b", sentence)
        assert re.search(r"\b(10|ten)\b", sentence)
        assert "table below" in sentence
        assert sentence.endswith(".")
        assert ". " not in sentence

    def test_the_description_lists_the_criteria_and_the_tools(self) -> None:
        description = self._draw().findtext(f"{self.SVG}desc", "")
        assert all(value in description for value in [*self.TITLES, *self.NAMES])

    def test_every_criterion_and_tool_has_a_cell_in_the_colours_of_its_score(self) -> None:
        palette = ScorePalette()
        root = self._draw()
        cells = self._cells(root)
        assert len(self._rects(root)) == len(self.TITLES) * len(self.NAMES) + len(ScoreGrid.LEGEND) + 1
        columns = [rect.get("x") for rect in cells[0]]
        assert len(set(columns)) == len(self.TITLES)
        for tool, rects in enumerate(cells):
            assert len({rect.get("y") for rect in rects}) == 1
            assert [rect.get("x") for rect in rects] == columns
            for criterion, rect in enumerate(rects):
                score = self._expected(criterion, tool)
                assert (rect.get("fill"), rect.get("stroke")) == (palette.fill(score), palette.stroke(score))

    def test_every_cell_holds_its_symbol_centred_and_an_absent_one_the_unscored_mark(self) -> None:
        root = self._draw()
        texts = self._texts(root)
        for tool, rects in enumerate(self._cells(root)):
            for criterion, rect in enumerate(rects):
                held = [text for text in texts if self._inside(rect, text)]
                score = self._expected(criterion, tool)
                assert [self._content(text) for text in held] == [score or ScoreGrid.UNSCORED_MARK]
                centre = self._number(rect, "x") + self._number(rect, "width") / 2
                assert held[0].get("text-anchor") == "middle"
                assert self._number(held[0], "x") == pytest.approx(centre, abs=1)

    @pytest.mark.parametrize("value", [*TITLES, *NAMES])
    def test_every_criterion_title_and_tool_name_is_drawn_in_full_on_two_lines_at_most(self, value: str) -> None:
        lines = LabelLayout().wrap(value, ScoreGrid.FONT_PX, ScoreGrid.LINES_MAX)
        drawn = [self._content(text) for text in self._texts(self._draw())]
        assert len(lines) <= 2
        assert " ".join(lines) == value
        assert all(line in drawn for line in lines)

    def test_every_column_holds_the_widest_line_of_its_header_and_its_padding(self) -> None:
        layout = LabelLayout()
        root = self._draw()
        width, _ = self._view(root)
        lefts = [self._number(rect, "x") for rect in self._cells(root)[0]]
        needed = [
            max(layout.width_px(line, ScoreGrid.FONT_PX) for line in layout.wrap(title, ScoreGrid.FONT_PX, 2))
            + 2 * ScoreGrid.PADDING_PX
            for title in self.TITLES
        ]
        for index, (before, after) in enumerate(itertools.pairwise(lefts)):
            assert after - before >= needed[index] - 0.1, self.TITLES[index]
        assert width - lefts[-1] >= needed[-1] - 2

    def test_a_column_of_a_short_title_keeps_the_least_width(self) -> None:
        benchmark = self._benchmark()
        short = [criterion._replace(title="A") for criterion in benchmark.criteria]
        root = ElementTree.fromstring(ScoreGrid().draw(benchmark._replace(criteria=short), "delivery"))
        columns = [self._number(rect, "x") for rect in self._cells(root)[0]]
        assert len(set(columns)) == len(self.TITLES)
        assert all(after - before >= ScoreGrid.CELL_PX_MIN - 0.1 for before, after in itertools.pairwise(columns))

    def test_a_tool_that_is_not_scored_has_no_row(self) -> None:
        drawn = self._packed("".join(self._content(text) for text in self._texts(self._draw())))
        assert "UnscoredCompanion" not in drawn

    def test_the_legend_shows_every_swatch_and_word_under_the_grid(self) -> None:
        palette = ScorePalette()
        root = self._draw()
        last = self._cells(root)[-1][0]
        bottom = self._number(last, "y") + self._number(last, "height")
        swatches = self._swatches(root)
        scores: List[Optional[str]] = [*ScoreGrid.LEGEND, None]
        assert [(rect.get("fill"), rect.get("stroke")) for rect in swatches] == [
            (palette.fill(score), palette.stroke(score)) for score in scores
        ]
        assert all(self._number(rect, "y") >= bottom for rect in swatches)
        for rect, score in zip(swatches, scores, strict=True):
            held = [self._content(text) for text in self._texts(root) if self._inside(rect, text)]
            assert held == [score or ScoreGrid.UNSCORED_MARK]
        legend = self._packed(
            "".join(self._content(text) for text in self._texts(root) if self._number(text, "y") > bottom)
        )
        words = [self._packed(value) for value in [*ScoreGrid.LEGEND.values(), ScoreGrid.UNSCORED]]
        assert all(value in legend for value in words)
        assert sorted(words, key=legend.index) == words

    def test_every_text_is_large_and_readable_on_the_background_and_none_is_turned(self) -> None:
        palette = ScorePalette()
        root = self._draw()
        texts = self._texts(root)
        assert texts
        assert {text.get("font-size") for text in texts} == {str(ScoreGrid.FONT_PX)}
        assert all(int(text.get("font-size", "0")) >= LabelLayout.SIZE_PX_MIN for text in texts)
        assert {text.get("fill") for text in texts} == {palette.text()}
        assert all(self._ratio(text.get("fill", ""), palette.background()) >= 4.5 for text in texts)
        assert all(len(text) == 0 for text in texts)
        assert all(element.get("transform") is None for element in root.iter())

    def test_no_label_leaves_the_image_or_overlaps_another(self) -> None:
        root = self._draw()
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
        elements = list(self._draw().iter())
        used = {element.get(name) for element in elements for name in ("fill", "stroke")} - {None}
        assert used <= self._colours()
        assert all(element.get("style") is None for element in elements)
        assert all(element.tag != f"{self.SVG}style" for element in elements)

    def test_there_is_no_script_link_or_date(self) -> None:
        text = ScoreGrid().draw(self._benchmark(), "delivery")
        root = ElementTree.fromstring(text)
        assert all(element.tag != f"{self.SVG}script" for element in root.iter())
        assert all(not name.endswith("href") for element in root.iter() for name in element.attrib)
        assert not re.search(r"\d{4}-\d{2}-\d{2}", text)

    def test_the_same_input_gives_the_same_bytes_with_line_feeds_only(self) -> None:
        first = ScoreGrid().draw(self._benchmark(), "delivery")
        second = ScoreGrid().draw(self._benchmark(), "delivery")
        assert first.encode("utf-8") == second.encode("utf-8")
        assert first.endswith("\n")
        assert "\r" not in first

    @pytest.mark.parametrize("group", ["nowhere", "measured"])
    def test_an_unknown_group_or_a_measured_group_is_refused(self, group: str) -> None:
        with pytest.raises(ValueError, match=group):
            ScoreGrid().draw(self._benchmark(), group)

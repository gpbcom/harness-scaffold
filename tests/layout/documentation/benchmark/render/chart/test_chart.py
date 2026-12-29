from __future__ import annotations

import re
from datetime import date
from pathlib import Path
from typing import List, Optional, Tuple
from xml.etree import ElementTree

import pytest

from tests.e2e.benchmark.catalog.criterion import Criterion as MeasuredCriterion
from tests.e2e.benchmark.page.page import ResultPage
from tests.e2e.benchmark.score.matrix import ScoreMatrix
from tests.e2e.benchmark.score.row import ScoredCriterion
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.cell import Cell
from tests.layout.documentation.benchmark.data.contender import Contender
from tests.layout.documentation.benchmark.data.criterion import Criterion
from tests.layout.documentation.benchmark.render.bar.bar import ScoreBar
from tests.layout.documentation.benchmark.render.chart.chart import BenchmarkChart
from tests.layout.documentation.benchmark.render.grid.grid import ScoreGrid
from tests.layout.documentation.benchmark.render.label.label import LabelLayout
from tests.layout.documentation.benchmark.render.palette.palette import ScorePalette
from tests.layout.documentation.benchmark.render.table.table import BenchmarkTable
from tests.layout.documentation.benchmark.result.result import HeadToHeadResult
from tests.layout.documentation.benchmark.rule.order.order import ScoreOrder


class TestBenchmarkChart:
    SVG = "{http://www.w3.org/2000/svg}"
    NAMES = ["BMAD", "OpenSpec", "Harness-Scaffold", "Spec Kit"]
    CHARTS = ("matrix", "ambiguity", "grid-delivery", "grid-wording")
    CASES = [
        (measured, chart)
        for measured, charts in ((False, CHARTS), (True, (*CHARTS, "head-to-head")))
        for chart in charts
    ]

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

    def _benchmark(self) -> Benchmark:
        return Benchmark(
            date=date(2026, 12, 29),
            engine_version="1.0.0",
            engine="harness-scaffold",
            key_figures=["criteria"],
            groups={"delivery": "Delivery", "wording": "Wording"},
            ambiguity_groups=["wording"],
            criteria=[
                Criterion(id="approval-gates", title="Approval gates", group="delivery", head_to_head=None),
                Criterion(id="one-commit", title="One commit per ticket", group="delivery", head_to_head=None),
                Criterion(id="token-use", title="Tokens used", group="delivery", head_to_head="tokens"),
                Criterion(id="vague-words", title="Vague words refused", group="wording", head_to_head=None),
            ],
            contenders=[
                self._contender("bmad", "BMAD"),
                self._contender("openspec", "OpenSpec"),
                self._contender("harness-scaffold", "Harness-Scaffold"),
                self._contender("spec-kit", "Spec Kit"),
                self._contender("aider", "Aider", scored=False),
            ],
            cells=[
                self._cell("harness-scaffold", "approval-gates", "✅"),
                self._cell("harness-scaffold", "one-commit", "✅"),
                self._cell("harness-scaffold", "token-use", "✅"),
                self._cell("bmad", "approval-gates", "✅"),
                self._cell("openspec", "approval-gates", "🟡"),
                self._cell("openspec", "token-use", "✅"),
                self._cell("spec-kit", "one-commit", "✅"),
                self._cell("bmad", "vague-words", "🟡"),
            ],
            coming_next=[],
        )

    def _pending(self, folder: Path) -> HeadToHeadResult:
        committed = Path(__file__).resolve().parents[6] / "docs" / "head-to-head" / "result.md"
        page = folder / "result.md"
        page.write_text(committed.read_text(encoding="utf-8"), encoding="utf-8")
        return HeadToHeadResult(page)

    def _row(self, measure: str, values: Tuple[float, Optional[float], float]) -> ScoredCriterion:
        criterion = MeasuredCriterion(
            id=measure, title=measure, measure=measure, better="lower", next_step="Build it.", nobody_wins=False
        )
        named = dict(zip(("bmad", "openspec", "harness-scaffold"), values, strict=True))
        return ScoredCriterion(criterion=criterion, values=named, ranks={}, winner=None)

    def _measured(self, folder: Path) -> HeadToHeadResult:
        matrix = ScoreMatrix(
            rows=[
                self._row("tokens", (1200, 1500, 900)),
                self._row("time-s", (61, 72, 43)),
                self._row("person-minutes", (14, 15, 6)),
                self._row("defects-after-merge", (4, 5, 1)),
                self._row("ambiguities-found", (2, None, 8)),
            ],
            gaps=[],
            versions={"bmad": "6.2.1", "openspec": "0.9.3", "harness-scaffold": "1.0.0"},
            usage={},
            tracked=[],
        )
        page = folder / "result.md"
        ResultPage().write(ResultPage().render(matrix, [], [], "full"), page)
        return HeadToHeadResult(page)

    def _root(self, text: str) -> ElementTree.Element:
        return ElementTree.fromstring(text)

    def _texts(self, root: ElementTree.Element) -> List[str]:
        return ["".join(element.itertext()) for element in root.iter(f"{self.SVG}text")]

    def _fills(self, element: ElementTree.Element, tag: str, inherited: Optional[str] = None) -> List[Optional[str]]:
        fill = element.get("fill", inherited)
        found = [fill] if element.tag == f"{self.SVG}{tag}" else []
        for child in element:
            found += self._fills(child, tag, fill)
        return found

    def _luminance(self, colour: str) -> float:
        channels = [int(colour[start : start + 2], 16) / 255 for start in (1, 3, 5)]
        linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4 for value in channels]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

    def _contrast(self, first: str, second: str) -> float:
        high, low = sorted((self._luminance(first), self._luminance(second)), reverse=True)
        return (high + 0.05) / (low + 0.05)

    def _svgs(self, folder: Path, measured: bool, chart: str) -> str:
        result = self._measured(folder) if measured else self._pending(folder)
        return BenchmarkChart().svg(chart, self._benchmark(), result)

    def test_the_renderers_given_are_kept(self) -> None:
        table, palette, grid, bar = BenchmarkTable(), ScorePalette(), ScoreGrid(), ScoreBar()
        chart = BenchmarkChart(table, palette, grid, bar)
        assert (chart.table, chart.palette, chart.grid, chart.bar) == (table, palette, grid, bar)

    @pytest.mark.parametrize(
        ("ambiguity", "measured", "expected"),
        [
            (True, False, ["matrix", "ambiguity", "grid-delivery", "grid-wording"]),
            (True, True, ["matrix", "ambiguity", "grid-delivery", "grid-wording", "head-to-head"]),
            (False, False, ["matrix", "grid-delivery", "grid-wording"]),
            (False, True, ["matrix", "grid-delivery", "grid-wording", "head-to-head"]),
        ],
    )
    def test_the_names_follow_the_groups_and_the_result(
        self, tmp_path: Path, ambiguity: bool, measured: bool, expected: List[str]
    ) -> None:
        benchmark = self._benchmark()
        if not ambiguity:
            benchmark = benchmark._replace(ambiguity_groups=[])
        result = self._measured(tmp_path) if measured else self._pending(tmp_path)
        assert BenchmarkChart().names(benchmark, result) == expected

    def test_a_group_wholly_measured_has_no_grid(self, tmp_path: Path) -> None:
        benchmark = self._benchmark()
        measured = Criterion(id="time", title="Time", group="speed", head_to_head="time-s")
        benchmark = benchmark._replace(
            groups={**benchmark.groups, "speed": "Speed"}, criteria=[*benchmark.criteria, measured]
        )
        assert "grid-speed" not in BenchmarkChart().names(benchmark, self._pending(tmp_path))

    def test_the_bars_and_grids_are_those_of_their_renderers(self, tmp_path: Path) -> None:
        benchmark = self._benchmark()
        expected = {
            "matrix": ScoreBar().plot(benchmark, ["delivery"]),
            "ambiguity": ScoreBar().plot(benchmark, ["wording"]),
            "grid-delivery": ScoreGrid().draw(benchmark, "delivery"),
            "grid-wording": ScoreGrid().draw(benchmark, "wording"),
        }
        chart = BenchmarkChart()
        result = self._pending(tmp_path)
        assert {name: chart.svg(name, benchmark, result) for name in expected} == expected

    @pytest.mark.parametrize("measured", [False, True])
    def test_the_files_are_one_svg_per_name(self, tmp_path: Path, measured: bool) -> None:
        chart = BenchmarkChart()
        benchmark = self._benchmark()
        result = self._measured(tmp_path) if measured else self._pending(tmp_path)
        files = chart.files(benchmark, result)
        assert files == {
            f"chart/{name}.svg": chart.svg(name, benchmark, result) for name in chart.names(benchmark, result)
        }
        assert len(files) == len(self.CHARTS) + int(measured)

    @pytest.mark.parametrize(("measured", "chart"), CASES)
    def test_a_chart_has_a_text_alternative(self, tmp_path: Path, measured: bool, chart: str) -> None:
        result = self._measured(tmp_path) if measured else self._pending(tmp_path)
        renderer = BenchmarkChart()
        root = self._root(renderer.svg(chart, self._benchmark(), result))
        assert root.tag == f"{self.SVG}svg"
        assert root.get("role") == "img"
        assert root.get("aria-labelledby") == "title desc"
        assert root.get("viewBox")
        title, description = list(root)[:2]
        assert (title.tag, title.get("id")) == (f"{self.SVG}title", "title")
        assert (description.tag, description.get("id")) == (f"{self.SVG}desc", "desc")
        assert title.text == renderer.title(chart, self._benchmark(), result)
        assert title.text is not None
        assert title.text.endswith(".")
        assert (description.text or "").strip()

    @pytest.mark.parametrize(("measured", "chart"), CASES)
    def test_a_chart_starts_with_its_background(self, tmp_path: Path, measured: bool, chart: str) -> None:
        root = self._root(self._svgs(tmp_path, measured, chart))
        width, height = (float(value) for value in root.attrib["viewBox"].split()[2:])
        first = list(root)[2]
        assert first.tag == f"{self.SVG}rect"
        assert first.get("fill") == ScorePalette().background()
        assert (float(first.attrib["width"]), float(first.attrib["height"])) == (width - 1, height - 1)

    @pytest.mark.parametrize(("measured", "chart"), CASES)
    def test_no_text_is_under_14_pixels(self, tmp_path: Path, measured: bool, chart: str) -> None:
        root = self._root(self._svgs(tmp_path, measured, chart))
        sizes = [float(element.attrib["font-size"]) for element in root.iter(f"{self.SVG}text")]
        assert sizes
        assert min(sizes) >= 14

    @pytest.mark.parametrize(("measured", "chart"), CASES)
    def test_every_colour_is_a_hexadecimal_attribute(self, tmp_path: Path, measured: bool, chart: str) -> None:
        root = self._root(self._svgs(tmp_path, measured, chart))
        for element in root.iter():
            assert element.tag != f"{self.SVG}style"
            assert "style" not in element.attrib
            for name in ("fill", "stroke"):
                colour = element.get(name)
                assert colour is None or colour == "none" or re.fullmatch(r"#[0-9a-fA-F]{6}", colour)

    @pytest.mark.parametrize(("measured", "chart"), CASES)
    def test_text_and_bars_contrast_with_the_background(self, tmp_path: Path, measured: bool, chart: str) -> None:
        root = self._root(self._svgs(tmp_path, measured, chart))
        background = ScorePalette().background()
        texts = self._fills(root, "text") + self._fills(root, "tspan")
        assert texts
        for fill in texts:
            assert fill is not None
            assert self._contrast(fill, background) >= 4.5, fill
        for rect in list(root.iter(f"{self.SVG}rect"))[1:]:
            stroke = rect.get("stroke")
            assert stroke is not None
            assert self._contrast(stroke, background) >= 3, stroke

    @pytest.mark.parametrize(("measured", "chart"), CASES)
    def test_a_chart_has_no_script_no_external_reference_and_no_date(
        self, tmp_path: Path, measured: bool, chart: str
    ) -> None:
        text = self._svgs(tmp_path, measured, chart)
        assert text.endswith("\n")
        assert "<script" not in text
        assert "href" not in text
        assert "url(" not in text
        assert text.count("http") == 1
        assert re.search(r"\d{4}-\d{2}-\d{2}", text) is None

    def test_a_pending_head_to_head_has_no_chart(self, tmp_path: Path) -> None:
        result = self._pending(tmp_path)
        assert not any("head-to-head" in path for path in BenchmarkChart().files(self._benchmark(), result))
        with pytest.raises(ValueError, match="head-to-head"):
            BenchmarkChart().svg("head-to-head", self._benchmark(), result)

    def test_a_full_head_to_head_is_sized_to_its_content_and_no_label_overlaps(self, tmp_path: Path) -> None:
        root = self._root(self._svgs(tmp_path, True, "head-to-head"))
        width, height = float(root.attrib["width"]), float(root.attrib["height"])
        assert root.get("viewBox") == f"0 0 {root.get('width')} {root.get('height')}"
        layout = LabelLayout()
        boxes = []
        for text in root.iter(f"{self.SVG}text"):
            assert text.get("font-size") == "16"
            assert "transform" not in text.attrib
            assert text.get("fill") == ScorePalette().text()
            x, y = float(text.attrib["x"]), float(text.attrib["y"])
            boxes.append(layout.box(x, y, text.text or "", 16, text.get("text-anchor", "start"), 0))
        assert all(left >= 0 and top >= 0 and right <= width and bottom <= height for left, top, right, bottom in boxes)
        longest = max(float(rect.attrib["width"]) for rect in list(root.iter(f"{self.SVG}rect"))[1:])
        assert longest == ScoreBar.BAR_PX
        assert width - max(right for _, _, right, _ in boxes) <= longest
        assert not any(
            layout.overlap(first, second) for index, first in enumerate(boxes) for second in boxes[index + 1 :]
        )

    def test_a_full_head_to_head_has_one_bar_per_measured_value(self, tmp_path: Path) -> None:
        root = self._root(self._svgs(tmp_path, True, "head-to-head"))
        rects = list(root.iter(f"{self.SVG}rect"))[1:]
        assert len(rects) == 5 * 3 - 1
        assert {(rect.get("fill"), rect.get("stroke")) for rect in rects} == {
            (ScorePalette().fill("🔌"), ScorePalette().stroke("🔌"))
        }
        assert {float(rect.attrib["height"]) for rect in rects} == {ScoreBar.THICKNESS_PX}
        assert not any(BenchmarkTable.PENDING in text for text in self._texts(root))

    def test_the_description_of_a_full_head_to_head_names_the_contenders(self, tmp_path: Path) -> None:
        root = self._root(self._svgs(tmp_path, True, "head-to-head"))
        description = (list(root)[1].text or "").casefold()
        for name in ("bmad", "openspec", "harness-scaffold"):
            assert name in description

    def test_the_matrix_stacks_one_segment_per_score_of_each_tool(self, tmp_path: Path) -> None:
        root = self._root(self._svgs(tmp_path, False, "matrix"))
        bar = ScoreBar()
        benchmark = self._benchmark()
        counts = [bar.counts(benchmark, tool.id, benchmark.matrix_groups()) for tool in benchmark.scored()]
        segments = sum(1 for of_tool in counts for count in of_tool.values() if count)
        background, legend = 1, len(ScoreOrder.ORDER)
        assert len(list(root.iter(f"{self.SVG}rect"))) == background + legend + segments

    def test_the_matrix_names_the_scored_contenders_only(self, tmp_path: Path) -> None:
        root = self._root(self._svgs(tmp_path, False, "matrix"))
        labels = " ".join(self._texts(root))
        description = list(root)[1].text or ""
        for name in self.NAMES:
            assert name in labels
            assert name in description
        assert "Aider" not in labels + description

    def test_a_contender_with_only_unread_or_partial_cells_is_not_said_to_meet_criteria(self, tmp_path: Path) -> None:
        benchmark = self._benchmark()
        kiro = self._contender("kiro", "Kiro")
        cells = [
            self._cell("kiro", "approval-gates", "❔"),
            self._cell("kiro", "one-commit", "🔌"),
        ]
        benchmark = benchmark._replace(
            contenders=[*benchmark.contenders, kiro],
            cells=[*benchmark.cells, *cells],
        )
        renderer = BenchmarkChart()
        root = self._root(renderer.svg("matrix", benchmark, self._pending(tmp_path)))
        description = list(root)[1].text or ""
        assert "Kiro: ✅ 0" in description
        assert "meets" not in description
        assert "Kiro: ✅ 0 · 🔌 1 · 🟡 0 · ❌ 0 · 1 of 2 compared." in description
        assert "meets" not in renderer.title("matrix", benchmark, self._pending(tmp_path))

    @pytest.mark.parametrize(("measured", "chart"), CASES)
    def test_the_same_input_gives_the_same_bytes(self, tmp_path: Path, measured: bool, chart: str) -> None:
        first = self._svgs(tmp_path, measured, chart)
        second = self._svgs(tmp_path, measured, chart)
        assert first.encode("utf-8") == second.encode("utf-8")

    def test_the_title_of_an_unknown_chart_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(ValueError, match="stars"):
            BenchmarkChart().title("stars", self._benchmark(), self._pending(tmp_path))

    @pytest.mark.parametrize("chart", ["stars", "grid-stars"])
    def test_an_unknown_chart_is_refused(self, tmp_path: Path, chart: str) -> None:
        with pytest.raises(ValueError, match=chart):
            BenchmarkChart().svg(chart, self._benchmark(), self._pending(tmp_path))

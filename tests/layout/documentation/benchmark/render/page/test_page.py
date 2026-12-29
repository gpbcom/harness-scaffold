from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Dict, List, Sequence

import pytest

from tests.e2e.benchmark.catalog.criterion import Criterion as MeasuredCriterion
from tests.e2e.benchmark.page.page import ResultPage
from tests.e2e.benchmark.score.matrix import ScoreMatrix
from tests.e2e.benchmark.score.row import ScoredCriterion
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.cell import Cell
from tests.layout.documentation.benchmark.data.contender import Contender
from tests.layout.documentation.benchmark.data.criterion import Criterion
from tests.layout.documentation.benchmark.data.section.combination import Combination
from tests.layout.documentation.benchmark.data.section.context import Context
from tests.layout.documentation.benchmark.data.section.figure import Figure
from tests.layout.documentation.benchmark.data.section.need import Need
from tests.layout.documentation.benchmark.data.source import Source
from tests.layout.documentation.benchmark.render.chart.chart import BenchmarkChart
from tests.layout.documentation.benchmark.render.evidence.evidence import EvidenceTable
from tests.layout.documentation.benchmark.render.fit.fit import FitLines
from tests.layout.documentation.benchmark.render.guide.guide import ToolGuide
from tests.layout.documentation.benchmark.render.page.page import BenchmarkPage
from tests.layout.documentation.benchmark.render.table.table import BenchmarkTable
from tests.layout.documentation.benchmark.result.result import HeadToHeadResult


class TestBenchmarkPage:
    CHART_FILES = [
        "chart/grid-delivery.svg",
        "chart/matrix.svg",
    ]

    def _contender(self, identifier: str, name: str) -> Contender:
        return Contender(
            id=identifier,
            name=name,
            maker="A maker",
            version="1.0.0",
            summary="A summary.",
            scored=True,
            sources=[Source(url=f"https://example.org/{identifier}", read=date(2026, 12, 1), vendor=False)],
        )

    def _benchmark(self) -> Benchmark:
        return Benchmark(
            date=date(2026, 12, 29),
            engine_version="1.0.0",
            engine="harness-scaffold",
            key_figures=["criteria", "contenders"],
            groups={"delivery": "Delivery"},
            criteria=[
                Criterion(id="approval-gates", title="Approval gates", group="delivery", head_to_head=None),
                Criterion(id="token-use", title="Tokens used", group="delivery", head_to_head="tokens"),
            ],
            contenders=[
                self._contender("bmad", "BMAD"),
                self._contender("openspec", "OpenSpec"),
                self._contender("harness-scaffold", "Harness-Scaffold"),
            ],
            cells=[
                Cell(
                    contender="harness-scaffold",
                    criterion="approval-gates",
                    score="✅",
                    words="Some words.",
                    sources=[],
                    evidence=None,
                    judgement=False,
                    value=None,
                )
            ],
            coming_next=[("Tracker sync", "T9.90")],
        )

    def _detailed(self) -> Benchmark:
        benchmark = self._benchmark()
        return benchmark._replace(
            groups={**benchmark.groups, "wording": "Wording", "timing": "Timing"},
            criteria=[
                *benchmark.criteria,
                Criterion(id="vague-words", title="Vague words", group="wording", head_to_head=None),
                Criterion(id="time-taken", title="Time taken", group="timing", head_to_head="time-s"),
            ],
            ambiguity_groups=["wording"],
            contexts=[Context(context="Alone", use=["bmad"], why="It is light.", engine="Heavier.", sources=[])],
            combinations=[Combination(title="Both", tools=["bmad"], how="In turn.", why="It helps.", sources=[])],
            needs=[
                Need(
                    id="light",
                    need="A light start",
                    tools=["openspec"],
                    why="for one change",
                    criteria=[],
                    weak_point=True,
                    sources=[],
                )
            ],
            evidence=[Figure(id="runs", label="Runs", value="Three", basis="Counted.", sources=[])],
        )

    def _image(self, chart: str, benchmark: Benchmark, result: HeadToHeadResult) -> str:
        return f"![{BenchmarkChart().title(chart, benchmark, result)}](chart/{chart}.svg)"

    def _pending(self, folder: Path) -> HeadToHeadResult:
        committed = Path(__file__).resolve().parents[6] / "docs" / "head-to-head" / "result.md"
        page = folder / "pending.md"
        page.write_text(committed.read_text(encoding="utf-8"), encoding="utf-8")
        return HeadToHeadResult(page)

    def _measured(self, folder: Path) -> HeadToHeadResult:
        criterion = MeasuredCriterion(
            id="tokens", title="Tokens", measure="tokens", better="lower", next_step="Build it.", nobody_wins=False
        )
        values = {"bmad": 1200.0, "openspec": 1500.0, "harness-scaffold": 900.0}
        matrix = ScoreMatrix(
            rows=[ScoredCriterion(criterion=criterion, values=dict(values), ranks={}, winner=None)],
            gaps=[],
            versions={"bmad": "6.2.1", "openspec": "0.9.3", "harness-scaffold": "1.0.0"},
            usage={},
            tracked=[],
        )
        page = folder / "measured.md"
        ResultPage().write(ResultPage().render(matrix, [], [], "full"), page)
        return HeadToHeadResult(page)

    def _block(self, name: str, body: str) -> List[str]:
        return [BenchmarkPage.BEGIN.format(name=name), "", body, "", BenchmarkPage.END.format(name=name)]

    def _page(self, bodies: Dict[str, str], names: Sequence[str] = BenchmarkPage.BLOCKS) -> str:
        lines = ["# The benchmark", "", "Written by hand before."]
        for name in names:
            lines += ["", f"## About {name}", "", *self._block(name, bodies[name])]
        lines += ["", "## The method", "", "Written by hand after.", ""]
        return "\n".join(lines)

    def _old(self) -> Dict[str, str]:
        return {name: f"old body of {name}" for name in BenchmarkPage.BLOCKS}

    def _folder(self, root: Path) -> Path:
        folder = root / "benchmark"
        folder.mkdir()
        (folder / BenchmarkPage.PAGE).write_text(self._page(self._old()), encoding="utf-8", newline="\n")
        return folder

    def _written(self, root: Path) -> Path:
        folder = self._folder(root)
        BenchmarkPage().write(folder, self._benchmark(), self._pending(root))
        return folder

    def test_the_blocks_are_read_without_the_blank_lines_around_them(self) -> None:
        assert BenchmarkPage().blocks(self._page(self._old())) == self._old()

    @pytest.mark.parametrize("marker", [BenchmarkPage.BEGIN, BenchmarkPage.END])
    def test_a_missing_marker_is_refused(self, marker: str) -> None:
        text = self._page(self._old()).replace(marker.format(name="matrix") + "\n", "")
        with pytest.raises(ValueError, match="matrix"):
            BenchmarkPage().blocks(text)

    @pytest.mark.parametrize("marker", [BenchmarkPage.BEGIN, BenchmarkPage.END])
    def test_a_duplicated_marker_is_refused(self, marker: str) -> None:
        line = marker.format(name="tools") + "\n"
        text = self._page(self._old()).replace(line, line + line)
        with pytest.raises(ValueError, match="tools"):
            BenchmarkPage().blocks(text)

    def test_blocks_out_of_order_are_refused(self) -> None:
        names = list(BenchmarkPage.BLOCKS)
        names[0], names[1] = names[1], names[0]
        with pytest.raises(ValueError, match=r"figures|head-to-head"):
            BenchmarkPage().blocks(self._page(self._old(), names))

    @pytest.mark.parametrize("name", ["figures", "best-for", "coming-next", "tools", "sources"])
    def test_a_text_block_is_the_table_of_its_name(self, tmp_path: Path, name: str) -> None:
        benchmark = self._benchmark()
        result = self._measured(tmp_path)
        table = BenchmarkTable()
        expected = {
            "figures": table.figures(benchmark, result),
            "best-for": table.best_for(benchmark),
            "coming-next": table.coming_next(benchmark),
            "tools": table.tools(benchmark),
            "sources": table.sources(benchmark),
        }
        assert BenchmarkPage().body(name, benchmark, result) == expected[name]

    @pytest.mark.parametrize("name", ["evidence", "contexts", "combinations", "better-fit"])
    def test_a_section_block_is_rendered_from_its_items(self, tmp_path: Path, name: str) -> None:
        benchmark = self._detailed()
        expected = {
            "evidence": EvidenceTable().evidence(benchmark),
            "contexts": ToolGuide().contexts(benchmark),
            "combinations": ToolGuide().combinations(benchmark),
            "better-fit": FitLines().bullets(benchmark),
        }
        assert BenchmarkPage().body(name, benchmark, self._pending(tmp_path)) == expected[name]

    def test_a_pending_head_to_head_is_its_table_without_an_image(self, tmp_path: Path) -> None:
        benchmark = self._benchmark()
        result = self._pending(tmp_path)
        body = BenchmarkPage().body("head-to-head", benchmark, result)
        assert body == BenchmarkTable().head_to_head(benchmark, result)

    def test_a_measured_head_to_head_starts_with_its_image(self, tmp_path: Path) -> None:
        benchmark = self._benchmark()
        result = self._measured(tmp_path)
        expected = [
            self._image("head-to-head", benchmark, result),
            "",
            BenchmarkTable().head_to_head(benchmark, result),
        ]
        assert BenchmarkPage().body("head-to-head", benchmark, result) == "\n".join(expected)

    def test_the_matrix_shows_the_bars_then_a_grid_before_each_table_that_has_one(self, tmp_path: Path) -> None:
        benchmark = self._detailed()
        result = self._pending(tmp_path)
        table = BenchmarkTable()
        expected = [
            self._image("matrix", benchmark, result),
            "",
            BenchmarkChart().bar.tally(benchmark, ["delivery", "timing"]),
            "",
            "**Delivery**",
            "",
            self._image("grid-delivery", benchmark, result),
            "",
            table.group(benchmark, result, "delivery"),
            "",
            "**Timing**",
            "",
            table.group(benchmark, result, "timing"),
        ]
        assert BenchmarkPage().body("matrix", benchmark, result) == "\n".join(expected)

    def test_the_ambiguity_block_shows_its_groups_under_their_bars(self, tmp_path: Path) -> None:
        benchmark = self._detailed()
        result = self._pending(tmp_path)
        expected = [
            self._image("ambiguity", benchmark, result),
            "",
            BenchmarkChart().bar.tally(benchmark, ["wording"]),
            "",
            "**Wording**",
            "",
            self._image("grid-wording", benchmark, result),
            "",
            BenchmarkTable().group(benchmark, result, "wording"),
        ]
        assert BenchmarkPage().body("ambiguity", benchmark, result) == "\n".join(expected)

    def test_the_ambiguity_block_without_a_group_says_so_with_no_image(self, tmp_path: Path) -> None:
        body = BenchmarkPage().body("ambiguity", self._benchmark(), self._pending(tmp_path))
        assert body == "No group is read for ambiguity."

    def test_no_block_names_a_theme(self, tmp_path: Path) -> None:
        page = BenchmarkPage()
        benchmark = self._detailed()
        result = self._measured(tmp_path)
        for name in page.BLOCKS:
            assert "#only-" not in page.body(name, benchmark, result), name

    def test_each_chart_file_is_linked_exactly_once(self, tmp_path: Path) -> None:
        page = BenchmarkPage()
        benchmark = self._detailed()
        result = self._measured(tmp_path)
        text = "\n".join(page.body(name, benchmark, result) for name in page.BLOCKS)
        files = BenchmarkChart().files(benchmark, result)
        assert "chart/head-to-head.svg" in files
        for name in files:
            assert text.count(f"]({name})") == 1, name
        assert text.count("](chart/") == len(files)

    def test_an_unknown_block_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(ValueError, match="stars"):
            BenchmarkPage().body("stars", self._benchmark(), self._pending(tmp_path))

    def test_rendering_changes_only_the_block_bodies(self, tmp_path: Path) -> None:
        page = BenchmarkPage()
        benchmark = self._benchmark()
        result = self._pending(tmp_path)
        bodies = {name: page.body(name, benchmark, result) for name in page.BLOCKS}
        assert page.render(self._page(self._old()), benchmark, result) == self._page(bodies)

    def test_rendering_twice_gives_the_same_text(self, tmp_path: Path) -> None:
        page = BenchmarkPage()
        result = self._measured(tmp_path)
        once = page.render(self._page(self._old()), self._benchmark(), result)
        assert page.render(once, self._benchmark(), result) == once

    def test_rendering_a_page_without_its_markers_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(ValueError, match="|".join(BenchmarkPage.BLOCKS)):
            BenchmarkPage().render("# No block\n", self._benchmark(), self._pending(tmp_path))

    def test_the_hand_written_prose_keeps_the_markers_and_drops_the_bodies(self) -> None:
        text = BenchmarkPage().hand(self._page(self._old()))
        assert "old body" not in text
        for name in BenchmarkPage.BLOCKS:
            assert BenchmarkPage.BEGIN.format(name=name) in text.splitlines()
            assert BenchmarkPage.END.format(name=name) in text.splitlines()
            assert f"## About {name}" in text.splitlines()
        assert "Written by hand before." in text
        assert "Written by hand after." in text

    @pytest.mark.parametrize("fence", ["```", "~~~"])
    def test_the_headings_leave_fenced_code_out(self, fence: str) -> None:
        text = f"# Title\n\n## First\n\n{fence}markdown\n## Not one\n{fence}\n\n### Sub\n\n## Second\n"
        assert BenchmarkPage().headings(text) == ["First", "Second"]

    def test_a_section_is_the_lines_up_to_the_next_heading(self) -> None:
        text = "# Title\n\n## First\n\nOne.\n\n### Sub\n\nTwo.\n\n## Second\n\nThree.\n"
        lines = [line for line in BenchmarkPage().section(text, "First").splitlines() if line]
        assert lines == ["One.", "### Sub", "Two."]

    def test_the_last_section_runs_to_the_end(self) -> None:
        section = BenchmarkPage().section("## First\n\nOne.\n\n## Second\n\nThree.\n", "Second")
        assert [line for line in section.splitlines() if line] == ["Three."]

    def test_an_absent_section_is_empty(self) -> None:
        assert BenchmarkPage().section("## First\n\nOne.\n", "Second") == ""

    def test_writing_returns_the_page_and_the_charts_sorted(self, tmp_path: Path) -> None:
        folder = self._folder(tmp_path)
        written = BenchmarkPage().write(folder, self._benchmark(), self._pending(tmp_path))
        assert written == sorted([folder / BenchmarkPage.PAGE, *(folder / name for name in self.CHART_FILES)])

    def test_writing_renders_the_page_and_the_charts_with_line_feeds(self, tmp_path: Path) -> None:
        folder = self._written(tmp_path)
        benchmark = self._benchmark()
        result = self._pending(tmp_path)
        expected = BenchmarkPage().render(self._page(self._old()), benchmark, result)
        assert (folder / BenchmarkPage.PAGE).read_bytes() == expected.encode("utf-8")
        for name, svg in BenchmarkChart().files(benchmark, result).items():
            assert (folder / name).read_bytes() == svg.encode("utf-8")

    def test_a_written_page_is_up_to_date(self, tmp_path: Path) -> None:
        folder = self._written(tmp_path)
        assert BenchmarkPage().stale(folder, self._benchmark(), self._pending(tmp_path)) == []

    def test_a_page_never_written_is_stale_in_every_block_and_chart(self, tmp_path: Path) -> None:
        folder = self._folder(tmp_path)
        stale = BenchmarkPage().stale(folder, self._benchmark(), self._pending(tmp_path))
        assert stale == sorted([*BenchmarkPage.BLOCKS, *self.CHART_FILES])

    @pytest.mark.parametrize("name", BenchmarkPage.BLOCKS)
    def test_an_edited_block_is_named(self, tmp_path: Path, name: str) -> None:
        folder = self._written(tmp_path)
        page = folder / BenchmarkPage.PAGE
        end = BenchmarkPage.END.format(name=name)
        text = page.read_text(encoding="utf-8").replace(end, f"Typed by hand.\n{end}")
        page.write_text(text, encoding="utf-8", newline="\n")
        assert BenchmarkPage().stale(folder, self._benchmark(), self._pending(tmp_path)) == [name]

    @pytest.mark.parametrize("name", CHART_FILES)
    def test_an_edited_chart_is_named(self, tmp_path: Path, name: str) -> None:
        folder = self._written(tmp_path)
        chart = folder / name
        chart.write_text(chart.read_text(encoding="utf-8") + "<!-- edited -->\n", encoding="utf-8", newline="\n")
        assert BenchmarkPage().stale(folder, self._benchmark(), self._pending(tmp_path)) == [name]

    @pytest.mark.parametrize("name", CHART_FILES)
    def test_a_deleted_chart_is_named(self, tmp_path: Path, name: str) -> None:
        folder = self._written(tmp_path)
        (folder / name).unlink()
        assert BenchmarkPage().stale(folder, self._benchmark(), self._pending(tmp_path)) == [name]

    def test_a_chart_left_over_is_named(self, tmp_path: Path) -> None:
        folder = self._written(tmp_path)
        (folder / "chart/gone-light.svg").write_text("<svg/>\n", encoding="utf-8")
        stale = BenchmarkPage().stale(folder, self._benchmark(), self._pending(tmp_path))
        assert stale == ["chart/gone-light.svg"]

    def test_writing_deletes_a_chart_left_over_and_no_other_file(self, tmp_path: Path) -> None:
        folder = self._written(tmp_path)
        leftover = folder / "chart/gone-light.svg"
        leftover.write_text("<svg/>\n", encoding="utf-8")
        other = folder / "chart/notes.txt"
        other.write_text("Kept.\n", encoding="utf-8")
        written = BenchmarkPage().write(folder, self._benchmark(), self._pending(tmp_path))
        assert not leftover.exists()
        assert leftover not in written
        assert other.is_file()

    def test_a_themed_chart_left_over_is_named_and_deleted(self, tmp_path: Path) -> None:
        folder = self._written(tmp_path)
        leftover = folder / "chart/matrix-light.svg"
        leftover.write_text("<svg/>\n", encoding="utf-8")
        page = BenchmarkPage()
        benchmark = self._benchmark()
        result = self._pending(tmp_path)
        assert page.stale(folder, benchmark, result) == ["chart/matrix-light.svg"]
        page.write(folder, benchmark, result)
        assert not leftover.exists()

    def test_a_chart_written_with_crlf_line_endings_is_not_stale(self, tmp_path: Path) -> None:
        folder = self._written(tmp_path)
        chart = folder / "chart/matrix.svg"
        text = chart.read_text(encoding="utf-8")
        chart.write_bytes(text.replace("\n", "\r\n").encode("utf-8"))
        assert BenchmarkPage().stale(folder, self._benchmark(), self._pending(tmp_path)) == []

    def test_a_changed_result_makes_the_measured_blocks_and_charts_stale(self, tmp_path: Path) -> None:
        folder = self._written(tmp_path)
        stale = BenchmarkPage().stale(folder, self._benchmark(), self._measured(tmp_path))
        for name in ("head-to-head", "matrix", "chart/head-to-head.svg"):
            assert name in stale

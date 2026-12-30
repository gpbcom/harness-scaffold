from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Dict, List, Optional

import pytest

from tests.e2e.benchmark.catalog.criterion import Criterion as MeasuredCriterion
from tests.e2e.benchmark.page.page import ResultPage
from tests.e2e.benchmark.score.matrix import ScoreMatrix
from tests.e2e.benchmark.score.row import ScoredCriterion
from tests.e2e.benchmark.spread.spread import MeasureSpread
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.cell import Cell
from tests.layout.documentation.benchmark.data.contender import Contender
from tests.layout.documentation.benchmark.data.criterion import Criterion
from tests.layout.documentation.benchmark.data.section.combination import Combination
from tests.layout.documentation.benchmark.data.section.context import Context
from tests.layout.documentation.benchmark.data.section.figure import Figure
from tests.layout.documentation.benchmark.data.section.need import Need
from tests.layout.documentation.benchmark.data.section.profile import Profile
from tests.layout.documentation.benchmark.data.source import Source
from tests.layout.documentation.benchmark.render.profile.profile import ToolProfile
from tests.layout.documentation.benchmark.render.table.table import BenchmarkTable
from tests.layout.documentation.benchmark.result.result import HeadToHeadResult
from tests.layout.documentation.benchmark.schema.schema import BenchmarkFile


class TestBenchmarkTable:
    def _source(self, name: str, read: Optional[date], vendor: bool = False) -> Source:
        return Source(url=f"https://example.org/{name}", read=read, vendor=vendor)

    def _contender(
        self, identifier: str, name: str, maker: str, version: str, source: Source, scored: bool = True
    ) -> Contender:
        return Contender(
            id=identifier,
            name=name,
            maker=maker,
            version=version,
            summary=f"The summary of {name}.",
            scored=scored,
            sources=[source],
        )

    def _contenders(self) -> List[Contender]:
        return [
            self._contender("bmad", "BMAD", "BMad Code", "6.2.1", self._source("bmad", date(2026, 12, 1), True)),
            self._contender("openspec", "OpenSpec", "Fission", "0.9.3", self._source("openspec", None)),
            self._contender(
                "harness-scaffold", "Harness-Scaffold", "gpbcom", "1.0.0", self._source("engine", date(2026, 12, 20))
            ),
            self._contender("spec-kit", "Spec Kit", "GitHub", "0.4.0", self._source("spec-kit", date(2026, 12, 10))),
            self._contender(
                "aider", "Aider", "Aider AI", "0.80", self._source("aider", date(2026, 12, 11)), scored=False
            ),
        ]

    def _criteria(self) -> List[Criterion]:
        rows = [
            ("approval-gates", "Approval gates", "delivery", None),
            ("one-commit", "One commit per ticket", "delivery", None),
            ("wording-checks", "Checks of wording", "specification", None),
            ("contradictions", "Contradictions", "specification", None),
            ("token-use", "Tokens used", "measured", "tokens"),
            ("elapsed-time", "Elapsed time", "measured", "time-s"),
        ]
        return [Criterion(id=row[0], title=row[1], group=row[2], head_to_head=row[3]) for row in rows]

    def _cell(self, contender: str, criterion: str, score: str, sources: Optional[List[Source]] = None) -> Cell:
        return Cell(
            contender=contender,
            criterion=criterion,
            score=score,
            words="Some words.",
            sources=sources if sources else [],
            evidence=None,
            judgement=False,
            value=None,
        )

    def _cells(self) -> List[Cell]:
        return [
            self._cell("harness-scaffold", "approval-gates", "✅"),
            self._cell("bmad", "approval-gates", "✅", [self._source("bmad", date(2026, 12, 15))]),
            self._cell("openspec", "approval-gates", "🟡", [self._source("openspec", date(2026, 12, 8))]),
            self._cell("harness-scaffold", "one-commit", "✅"),
            self._cell("bmad", "one-commit", "❌", [self._source("cell", date(2026, 12, 5))]),
            self._cell("openspec", "one-commit", "❌"),
            self._cell("spec-kit", "one-commit", "🔌"),
            self._cell("bmad", "wording-checks", "🟡"),
            self._cell("openspec", "wording-checks", "❔"),
            self._cell("spec-kit", "wording-checks", "✅"),
            self._cell("harness-scaffold", "contradictions", "🟡"),
            self._cell("bmad", "contradictions", "➖"),
            self._cell("spec-kit", "contradictions", "❌"),
            self._cell("harness-scaffold", "token-use", "✅"),
            self._cell("spec-kit", "token-use", "❌"),
        ]

    def _benchmark(
        self, criteria: Optional[List[Criterion]] = None, coming_next: Optional[List[str]] = None
    ) -> Benchmark:
        return Benchmark(
            date=date(2026, 12, 29),
            engine_version="1.0.0",
            engine="harness-scaffold",
            key_figures=["criteria", "engine-top", "sources", "contenders"],
            groups={"delivery": "Delivery", "specification": "Specification", "measured": "Measured"},
            criteria=criteria if criteria else self._criteria(),
            contenders=self._contenders(),
            cells=self._cells(),
            coming_next=[(title, "T9.90") for title in (["Tracker sync"] if coming_next is None else coming_next)],
        )

    def _pending(self, folder: Path) -> HeadToHeadResult:
        committed = Path(__file__).resolve().parents[6] / "docs" / "head-to-head" / "result.md"
        page = folder / "result.md"
        page.write_text(committed.read_text(encoding="utf-8"), encoding="utf-8")
        return HeadToHeadResult(page)

    def _row(self, measure: str, bmad: float, openspec: Optional[float], engine: float) -> ScoredCriterion:
        criterion = MeasuredCriterion(
            id=measure, title=measure, measure=measure, better="lower", next_step="Build it.", nobody_wins=False
        )
        values = {"bmad": bmad, "openspec": openspec, "harness-scaffold": engine}
        return ScoredCriterion(criterion=criterion, values=values, ranks={}, winner=None)

    def _spread(self, contender: str, sample: str, median: float) -> MeasureSpread:
        return MeasureSpread(
            contender=contender,
            sample=sample,
            measure="tokens",
            median=median,
            low=median - 100,
            high=median + 100,
            runs=3,
        )

    def _measured(self, folder: Path) -> HeadToHeadResult:
        matrix = ScoreMatrix(
            rows=[
                self._row("tokens", 1200, 1500, 900),
                self._row("time-s", 61, 72, 43),
                self._row("person-minutes", 14, 15, 6),
                self._row("defects-after-merge", 4, 5, 1),
                self._row("ambiguities-found", 2, None, 8),
            ],
            gaps=[],
            versions={"bmad": "6.2.1", "openspec": "0.9.3", "harness-scaffold": "1.0.0"},
            usage={},
            tracked=[],
        )
        spreads = [self._spread("bmad", "new", 1200.0), self._spread("bmad", "existing", 2000.0)]
        page = folder / "result.md"
        ResultPage().write(ResultPage().render(matrix, spreads, [], "full"), page)
        return HeadToHeadResult(page)

    def _split(self, text: str) -> List[List[str]]:
        return [
            [cell.strip() for cell in line.strip().strip("|").split("|")]
            for line in text.splitlines()
            if line.startswith("|")
        ]

    def _by_first(self, text: str) -> Dict[str, List[str]]:
        return {cells[0].casefold(): cells[1:] for cells in self._split(text)}

    def _by_criterion(self, text: str) -> Dict[str, List[str]]:
        rows = [cells for cells in self._split(text) if cells[0] != "---"]
        return {column[0].casefold(): list(column[1:]) for column in zip(*rows, strict=True)}

    def test_every_key_figure_has_a_label(self) -> None:
        assert set(BenchmarkTable.FIGURE_LABELS) == set(BenchmarkFile.FIGURES)

    @pytest.mark.parametrize(
        ("figure", "value"),
        [
            ("contenders", 3),
            ("criteria", 6),
            ("groups", 3),
            ("sources", 6),
            ("engine-top", 3),
            ("engine-sole-top", 2),
        ],
    )
    def test_each_key_figure_is_counted_from_the_data(self, tmp_path: Path, figure: str, value: int) -> None:
        assert BenchmarkTable().figure(self._benchmark(), self._pending(tmp_path), figure) == value

    def test_an_unknown_key_figure_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(ValueError, match="stars"):
            BenchmarkTable().figure(self._benchmark(), self._pending(tmp_path), "stars")

    def test_the_figures_block_says_the_date_the_version_and_each_key_figure_in_order(self, tmp_path: Path) -> None:
        labels = BenchmarkTable.FIGURE_LABELS
        expected = [
            "Sources read on 2026-12-29. Version scored: 1.0.0.",
            "",
            "| Key figure | Value |",
            "| --- | --- |",
            f"| {labels['criteria']} | 6 |",
            f"| {labels['engine-top']} | 3 |",
            f"| {labels['sources']} | 6 |",
            f"| {labels['contenders']} | 3 |",
        ]
        assert BenchmarkTable().figures(self._benchmark(), self._pending(tmp_path)) == "\n".join(expected)

    def test_a_pending_head_to_head_says_so_and_shows_only_the_versions(self, tmp_path: Path) -> None:
        text = BenchmarkTable().head_to_head(self._benchmark(), self._pending(tmp_path))
        lines = text.splitlines()
        assert lines[:4] == [BenchmarkTable.PENDING, "", "| Contender | Version |", "| --- | --- |"]
        rows = self._split("\n".join(lines[4:]))
        assert [row[0].casefold() for row in rows] == ["bmad", "openspec", "harness-scaffold"]
        assert [row[1:] for row in rows] == [["not measured"]] * 3
        assert "Tokens" not in text

    def test_a_full_head_to_head_has_one_row_per_contender_under_its_header(self, tmp_path: Path) -> None:
        text = BenchmarkTable().head_to_head(self._benchmark(), self._measured(tmp_path))
        header = "| Contender | Version | Tokens | Time (s) | Person's minutes | Defects after the merge | "
        assert text.splitlines()[0] == header + "Ambiguities found |"
        assert BenchmarkTable.PENDING not in text
        rows = self._split(text)[2:]
        assert [row[0].casefold() for row in rows] == ["bmad", "openspec", "harness-scaffold"]
        assert [row[1] for row in rows] == ["6.2.1", "0.9.3", "1.0.0"]

    def test_a_full_head_to_head_writes_each_measure_with_its_spread(self, tmp_path: Path) -> None:
        text = BenchmarkTable().head_to_head(self._benchmark(), self._measured(tmp_path))
        assert self._by_first(text)["bmad"][1] == (
            "new: 1200.0 (1100.0 to 1300.0); existing: 2000.0 (1900.0 to 2100.0)"
        )

    def test_a_measure_without_a_spread_is_the_cell_of_the_result(self, tmp_path: Path) -> None:
        rows = self._by_first(BenchmarkTable().head_to_head(self._benchmark(), self._measured(tmp_path)))
        assert rows["openspec"][1:] == ["1500.00", "72.00", "15.00", "5.00", "not measured"]
        assert rows["harness-scaffold"][1:] == ["900.00", "43.00", "6.00", "1.00", "8.00"]

    def test_best_for_names_the_contenders_on_top_of_the_most_criteria_of_each_group(self) -> None:
        text = BenchmarkTable().best_for(self._benchmark())
        assert text.splitlines()[:2] == ["| Group | Best scored |", "| --- | --- |"]
        rows = self._split(text)[2:]
        assert [row[0] for row in rows] == ["Delivery", "Specification", "Measured"]
        assert rows[0][1] == "Harness-Scaffold"
        assert sorted(rows[1][1].split(", ")) == ["Harness-Scaffold", "Spec Kit"]
        assert rows[2][1] == "none"

    def _matrix_tables(self, text: str) -> Dict[str, Dict[str, List[str]]]:
        tables: Dict[str, Dict[str, List[str]]] = {}
        for part in text.split("\n\n**"):
            title, table = part.removeprefix("**").split("**\n\n")
            tables[title] = self._by_criterion(table)
        return tables

    def test_the_matrix_has_one_table_per_group_in_order_with_the_scored_contenders_as_rows(
        self, tmp_path: Path
    ) -> None:
        text = BenchmarkTable().matrix(self._benchmark(), self._pending(tmp_path))
        lines = text.splitlines()
        header = "| Tool | Approval gates | One commit per ticket |"
        assert lines[:4] == ["**Delivery**", "", header, "| --- | --- | --- |"]
        assert [line for line in lines if line.startswith("**")] == [
            "**Delivery**",
            "**Specification**",
            "**Measured**",
        ]
        assert len([line for line in lines if line.startswith("| Tool |")]) == 3
        assert lines[lines.index("**Specification**") - 1] == ""
        assert self._matrix_tables(text)["Delivery"]["tool"] == ["BMAD", "OpenSpec", "Harness-Scaffold", "Spec Kit"]

    @pytest.mark.parametrize(
        ("group", "title", "cells"),
        [
            ("Delivery", "Approval gates", ["✅ Some words.", "🟡 Some words.", "✅ Some words.", "❔"]),
            (
                "Delivery",
                "One commit per ticket",
                ["❌ Some words.", "❌ Some words.", "✅ Some words.", "🔌 Some words."],
            ),
            ("Specification", "Checks of wording", ["🟡 Some words.", "❔ Some words.", "unscored", "✅ Some words."]),
            ("Specification", "Contradictions", ["➖ Some words.", "❔", "🟡 Some words.", "❌ Some words."]),
            ("Measured", "Tokens used", ["pending", "pending", "pending", "❌ Some words."]),
            ("Measured", "Elapsed time", ["pending", "pending", "pending", "❔"]),
        ],
    )
    def test_each_cell_of_a_pending_matrix(self, tmp_path: Path, group: str, title: str, cells: List[str]) -> None:
        text = BenchmarkTable().matrix(self._benchmark(), self._pending(tmp_path))
        assert self._matrix_tables(text)[group][title.casefold()] == cells

    @pytest.mark.parametrize(
        ("title", "cells"),
        [
            ("Tokens used", ["1200.00", "1500.00", "900.00", "❌ Some words."]),
            ("Elapsed time", ["61.00", "72.00", "43.00", "❔"]),
        ],
    )
    def test_a_measured_row_takes_its_cells_from_the_result(self, tmp_path: Path, title: str, cells: List[str]) -> None:
        text = BenchmarkTable().matrix(self._benchmark(), self._measured(tmp_path))
        assert self._matrix_tables(text)["Measured"][title.casefold()] == cells

    def test_a_measured_row_the_result_lacks_reads_not_measured(self, tmp_path: Path) -> None:
        missing = Criterion(id="missing", title="Missing row", group="measured", head_to_head="no-such-row")
        benchmark = self._benchmark(criteria=[*self._criteria(), missing])
        text = BenchmarkTable().matrix(benchmark, self._measured(tmp_path))
        assert self._matrix_tables(text)["Measured"]["missing row"] == ["not measured"] * 3 + ["❔"]

    def test_tools_lists_every_contender_but_the_engine_in_file_order(self) -> None:
        text = BenchmarkTable().tools(self._benchmark())
        headings = [line for line in text.splitlines() if line.startswith("### ")]
        assert headings == ["### BMAD", "### OpenSpec", "### Spec Kit", "### Aider"]

    @pytest.mark.parametrize(
        ("name", "maker", "version", "bullet"),
        [
            (
                "BMAD",
                "BMad Code",
                "6.2.1",
                "- [https://example.org/bmad](https://example.org/bmad), read 2026-12-01 (vendor)",
            ),
            (
                "OpenSpec",
                "Fission",
                "0.9.3",
                "- [https://example.org/openspec](https://example.org/openspec), read on an unknown date",
            ),
            (
                "Aider",
                "Aider AI",
                "0.80",
                "- [https://example.org/aider](https://example.org/aider), read 2026-12-11",
            ),
        ],
    )
    def test_each_tool_says_its_maker_version_summary_and_sources(
        self, name: str, maker: str, version: str, bullet: str
    ) -> None:
        text = BenchmarkTable().tools(self._benchmark())
        section = text.split(f"### {name}\n", 1)[1].split("\n### ", 1)[0]
        expected = ["", f"Made by {maker}. Version read: {version}.", "", f"The summary of {name}.", "", bullet]
        assert section.rstrip("\n").splitlines() == expected

    def test_the_sources_are_each_url_once_sorted_with_the_latest_date_and_the_vendor_mark(self) -> None:
        rows = [
            ("aider", "2026-12-11"),
            ("bmad", "2026-12-15 (vendor)"),
            ("cell", "2026-12-05"),
            ("engine", "2026-12-20"),
            ("openspec", "2026-12-08"),
            ("spec-kit", "2026-12-10"),
        ]
        expected = [f"- [https://example.org/{name}](https://example.org/{name}), read {read}" for name, read in rows]
        assert BenchmarkTable().sources(self._benchmark()) == "\n".join(expected)

    def _engine_cell(self, words: str, evidence: Optional[str]) -> Cell:
        return self._cell("harness-scaffold", "approval-gates", "✅")._replace(words=words, evidence=evidence)

    def test_a_group_is_headed_by_its_criteria_and_has_one_row_per_scored_contender(self, tmp_path: Path) -> None:
        text = BenchmarkTable().group(self._benchmark(), self._pending(tmp_path), "delivery")
        expected = [
            "| Tool | Approval gates | One commit per ticket |",
            "| --- | --- | --- |",
            "| BMAD | ✅ Some words. | ❌ Some words. |",
            "| OpenSpec | 🟡 Some words. | ❌ Some words. |",
            "| Harness-Scaffold | ✅ Some words. | ✅ Some words. |",
            "| Spec Kit | ❔ | 🔌 Some words. |",
        ]
        assert text == "\n".join(expected)

    def test_a_criterion_without_an_engine_cell_is_unscored(self, tmp_path: Path) -> None:
        text = BenchmarkTable().group(self._benchmark(), self._pending(tmp_path), "specification")
        assert self._by_criterion(text)["checks of wording"][2] == "unscored"

    def test_the_words_of_a_cell_keep_to_one_cell_and_one_line(self, tmp_path: Path) -> None:
        benchmark = self._benchmark()._replace(cells=[self._engine_cell("A | B\nthen C.", None)])
        text = BenchmarkTable().group(benchmark, self._pending(tmp_path), "delivery")
        assert text.splitlines()[4] == "| Harness-Scaffold | ✅ A \\| B then C. | unscored |"

    def test_an_engine_cell_links_its_evidence_and_no_other_cell_does(self, tmp_path: Path) -> None:
        other = self._cell("bmad", "approval-gates", "✅")._replace(evidence="../manual/other.md")
        engine = self._engine_cell("Some words.", "../manual/gates.md")
        benchmark = self._benchmark()._replace(cells=[other, engine])
        text = BenchmarkTable().group(benchmark, self._pending(tmp_path), "delivery")
        cells = self._by_criterion(text)["approval gates"]
        assert cells[0] == "✅ Some words."
        assert cells[2] == "✅ Some words. ([evidence](../manual/gates.md))"

    def test_a_measured_row_of_a_group_takes_its_cells_from_the_result(self, tmp_path: Path) -> None:
        text = BenchmarkTable().group(self._benchmark(), self._measured(tmp_path), "measured")
        assert self._by_criterion(text)["tokens used"] == ["1200.00", "1500.00", "900.00", "❌ Some words."]

    def test_an_unknown_group_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(ValueError, match="stars"):
            BenchmarkTable().group(self._benchmark(), self._pending(tmp_path), "stars")

    def test_the_matrix_leaves_the_ambiguity_groups_out(self, tmp_path: Path) -> None:
        benchmark = self._benchmark()._replace(ambiguity_groups=["specification"])
        result = self._pending(tmp_path)
        table = BenchmarkTable()
        expected = [
            f"**Delivery**\n\n{table.group(benchmark, result, 'delivery')}",
            f"**Measured**\n\n{table.group(benchmark, result, 'measured')}",
        ]
        assert table.matrix(benchmark, result) == "\n\n".join(expected)

    def test_a_tool_with_a_profile_is_followed_by_its_description(self) -> None:
        profile = Profile(
            contender="bmad",
            what="A method.",
            strengths=["Many agents."],
            gaps=["No gate."],
            choose_when="For planning.",
            sources=[self._source("profile", date(2026, 12, 3))],
        )
        benchmark = self._benchmark()._replace(profiles=[profile])
        text = BenchmarkTable().tools(benchmark)
        section = text.split("### BMAD\n", 1)[1].split("\n### ", 1)[0]
        bullet = "- [https://example.org/bmad](https://example.org/bmad), read 2026-12-01 (vendor)"
        assert section.rstrip("\n").endswith(f"{bullet}\n\n{ToolProfile().describe(benchmark, 'bmad')}")
        assert "**What it is.**" not in text.split("### OpenSpec\n", 1)[1]

    def test_the_sources_list_every_source_of_every_section(self) -> None:
        def source(name: str) -> List[Source]:
            return [self._source(name, date(2026, 12, 2))]

        benchmark = self._benchmark()._replace(
            profiles=[Profile("bmad", "W.", ["S."], ["G."], "C.", source("zz-profile"))],
            contexts=[Context("C.", ["bmad"], "W.", "E.", source("zz-context"))],
            combinations=[Combination("T.", ["bmad"], "H.", "W.", source("zz-combination"))],
            needs=[Need("n", "N.", ["bmad"], "W", [], False, source("zz-need"))],
            evidence=[Figure("f", "L.", "1", "B.", source("zz-figure"))],
        )
        lines = BenchmarkTable().sources(benchmark).splitlines()
        names = ["zz-combination", "zz-context", "zz-figure", "zz-need", "zz-profile"]
        assert lines[-5:] == [
            f"- [https://example.org/{name}](https://example.org/{name}), read 2026-12-02" for name in names
        ]

    def test_coming_next_is_a_table_of_the_capabilities(self) -> None:
        expected = ["| Capability | Roadmap ticket |", "| --- | --- |", "| Tracker sync | T9.90 |"]
        assert BenchmarkTable().coming_next(self._benchmark()) == "\n".join(expected)

    def test_nothing_coming_next_reads_none(self) -> None:
        assert BenchmarkTable().coming_next(self._benchmark(coming_next=[])) == "None."

    def test_no_block_ends_with_a_newline(self, tmp_path: Path) -> None:
        table = BenchmarkTable()
        benchmark = self._benchmark()
        result = self._measured(tmp_path)
        texts = [
            table.figures(benchmark, result),
            table.head_to_head(benchmark, result),
            table.best_for(benchmark),
            table.matrix(benchmark, result),
            table.tools(benchmark),
            table.coming_next(benchmark),
            table.sources(benchmark),
        ]
        assert [text.endswith("\n") for text in texts] == [False] * len(texts)

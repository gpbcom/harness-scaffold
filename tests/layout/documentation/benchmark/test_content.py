from __future__ import annotations

import datetime
import json
import re
import xml.etree.ElementTree as ElementTree
from pathlib import Path
from typing import ClassVar, Dict, List, Tuple

import pytest

from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.render.chart.chart import BenchmarkChart
from tests.layout.documentation.benchmark.render.label.label import LabelLayout
from tests.layout.documentation.benchmark.render.page.page import BenchmarkPage
from tests.layout.documentation.benchmark.render.table.table import BenchmarkTable
from tests.layout.documentation.benchmark.result.result import HeadToHeadResult
from tests.layout.documentation.benchmark.schema.schema import BenchmarkFile


class TestPublishedBenchmark:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[4]
    FOLDER: ClassVar[Path] = ROOT / "docs" / "benchmark"
    PAGE: ClassVar[Path] = FOLDER / "index.md"
    DATA: ClassVar[Path] = FOLDER / "benchmark.yaml"
    CHART: ClassVar[Path] = FOLDER / "chart"
    RESULT: ClassVar[Path] = ROOT / "docs" / "head-to-head" / "result.md"
    DOCS: ClassVar[Path] = ROOT / "docs"
    MKDOCS: ClassVar[Path] = ROOT / "mkdocs.yml"
    TICKET_GRAPH: ClassVar[Path] = DOCS / "specs" / "00-vision" / "roadmap" / "phases" / "gantt" / "ticket-graph.json"
    REPOSITORY: ClassVar[str] = "https://github.com/gpbcom/harness-scaffold/blob/develop/"
    SHIPS: ClassVar[str] = "ships in 1.0.0"
    TICKET: ClassVar[str] = r"\bT[0-9]\.[0-9]{2}\b"
    IMAGE: ClassVar[str] = r"!\[.*?\]\(([^)\s]+)\)"
    COLOUR: ClassVar[str] = r"#(?:[0-9a-fA-F]{3}){1,2}"
    UNDRAWN: ClassVar[Tuple[str, ...]] = ("title", "desc", "metadata", "defs", "style")
    CONTRAST_MIN: ClassVar[float] = 4.5
    CHART_FILES: ClassVar[Tuple[Path, ...]] = tuple(sorted(CHART.glob("*.svg")))
    SCORED: ClassVar[Tuple[str, ...]] = (
        "harness-scaffold",
        "bmad",
        "spec-kit",
        "openspec",
        "gsd-core",
        "kiro",
        "superpowers",
        "ruflo",
        "task-master",
        "claude-code",
        "codex",
        "github-copilot",
        "tessl",
        "ecc",
        "superclaude",
        "prps",
        "spec-kitty",
        "agent-os",
        "conductor",
        "ai-dev-tasks",
        "grok-build",
        "gemini-cli",
        "antigravity-cli",
        "devin",
        "factory",
        "jules",
        "spec-workflow-mcp",
        "mattpocock-skills",
        "opencode",
        "pi",
        "oh-my-openagent",
        "oh-my-claudecode",
        "backpass",
    )
    FIRST_READ: ClassVar[datetime.date] = datetime.date(2026, 12, 3)
    BETTER_FIT: ClassVar[str] = "Where others are a better fit"
    WEAK_POINTS: ClassVar[Tuple[str, ...]] = (
        "fast-lane",
        "community",
        "reach",
        "learning",
        "evaluation",
        "company-layer",
    )
    FIGURES: ClassVar[Tuple[Tuple[str, str], ...]] = (
        ("p0-tokens", "1.24 billion"),
        ("p0-tickets", "25"),
        ("coordinator-tokens", "754 million"),
    )
    PRIVATE_FRAMINGS: ClassVar[Tuple[str, ...]] = (
        "finished 1.0",
        "end of P10",
        "for its owner",
        "for the owner",
        "owner's request",
        "should learn",
        "battle tested",
        "battle-tested",
        "Q14",
        "taken as closed",
        "in my reading",
        "my count",
        "(B, ",
        "(S, ",
        "(G, ",
    )
    SUB_SECTIONS: ClassVar[Tuple[Tuple[str, str], ...]] = (
        ("What Harness-Scaffold does best", "### The evidence behind it"),
        ("Who is best for what", "### Which tool, by context"),
        ("Who is best for what", "### Combinations"),
        ("The matrix by group", "### Ambiguity, wording and scale"),
        ("Where others are a better fit", "### When another tool fits better"),
    )
    MEASURED: ClassVar[str] = "measured"
    MEASURES: ClassVar[Tuple[str, ...]] = (
        "tokens",
        "time-s",
        "person-minutes",
        "defects-after-merge",
        "ambiguities-found",
    )
    MATRIX_GROUPS: ClassVar[Tuple[Tuple[str, str], ...]] = (
        ("identity", "Identity"),
        ("specifications", "Specifications"),
        ("execution", "Execution"),
        ("control", "Control"),
        ("team", "Team and product"),
        ("operations", "Operations"),
        ("measured", "Measured by the head-to-head"),
    )
    MATRIX_CRITERIA: ClassVar[Tuple[Tuple[str, Tuple[str, ...]], ...]] = (
        (
            "identity",
            ("Form factor", "Licence", "Maturity", "Install and platforms", "AI tools", "Languages"),
        ),
        (
            "specifications",
            (
                "Spec model",
                "IDs and traceability",
                "Elicitation",
                "Defining the needs",
                "Semantic ambiguity",
                "Entities and data model",
                "Personas",
                "Brownfield and reverse engineering",
            ),
        ),
        (
            "execution",
            ("Planning graph", "Parallel execution and worktrees", "Who runs the agents", "Headless or CI"),
        ),
        (
            "control",
            (
                "Deterministic gates",
                "Rule enforcement",
                "AI tool settings and hooks",
                "Review",
                "Git workflow and pull requests",
                "PM and board",
            ),
        ),
        ("team", ("Several people", "Black-box QA", "UI mock-ups and screenshots", "Upgrades and overrides")),
        (
            "operations",
            ("Progress and cost observability", "Documentation", "Learning curve and process weight", "Lock-in"),
        ),
    )
    AMBIGUITY_GROUPS: ClassVar[Tuple[Tuple[str, str], ...]] = (("ambiguity", "Ambiguity, wording and scale"),)
    AMBIGUITY_CRITERIA: ClassVar[Tuple[Tuple[str, Tuple[str, ...]], ...]] = (
        (
            "ambiguity",
            (
                "Finding and resolving ambiguity",
                "Wording and vocabulary",
                "Modelling complex business logic",
                "Scale of the specification corpus",
                "Traceability and change",
            ),
        ),
    )

    def _benchmark(self) -> Benchmark:
        return BenchmarkFile(self.DATA).read()

    def _result(self) -> HeadToHeadResult:
        return HeadToHeadResult(self.RESULT)

    def _page(self) -> str:
        return self.PAGE.read_text(encoding="utf-8")

    def _block(self, name: str) -> str:
        assert name in BenchmarkPage.BLOCKS
        page = self._page()
        assert [block for block in BenchmarkPage.BLOCKS if BenchmarkPage.BEGIN.format(name=block) not in page] == []
        return BenchmarkPage().blocks(page)[name]

    def _titles(self, group: str) -> Tuple[str, ...]:
        return tuple(criterion.title for criterion in self._benchmark().criteria if criterion.group == group)

    def _missing_cells(self, benchmark: Benchmark, tools: List[str], groups: List[str]) -> List[Tuple[str, str]]:
        criteria = [c.id for c in benchmark.criteria if c.group in groups and c.head_to_head is None]
        assert criteria
        assert tools
        return [(tool, criterion) for tool in tools for criterion in criteria if not benchmark.cell(tool, criterion)]

    def _other_tools(self, benchmark: Benchmark) -> List[str]:
        return [contender.id for contender in benchmark.scored() if contender.id != benchmark.engine]

    def _published(self, evidence: str) -> bool:
        target = evidence.split("#")[0]
        if target.startswith(self.REPOSITORY):
            path = (self.ROOT / target.removeprefix(self.REPOSITORY)).resolve()
            return path != self.ROOT and path.is_relative_to(self.ROOT) and path.exists()
        path = (self.FOLDER / target).resolve()
        if "://" in target or not path.is_relative_to(self.DOCS) or not path.is_file() or path.name == "README.md":
            return False
        return path.relative_to(self.DOCS).as_posix() in self.MKDOCS.read_text(encoding="utf-8")

    def _local_name(self, element: ElementTree.Element) -> str:
        return element.tag.rsplit("}", 1)[-1]

    def _luminance(self, colour: str) -> float:
        assert re.fullmatch(self.COLOUR, colour), colour
        digits = colour[1:]
        if len(digits) == 3:
            digits = "".join(digit * 2 for digit in digits)
        channels = [int(digits[start : start + 2], 16) / 255 for start in (0, 2, 4)]
        red, green, blue = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        return 0.2126 * red + 0.7152 * green + 0.0722 * blue

    def _contrast(self, first: str, second: str) -> float:
        darker, lighter = sorted((self._luminance(first), self._luminance(second)))
        return (lighter + 0.05) / (darker + 0.05)

    def test_the_matrix_part_has_its_seven_groups_in_order(self) -> None:
        benchmark = self._benchmark()

        groups = [(group, benchmark.groups[group]) for group in benchmark.matrix_groups()]

        assert groups == list(self.MATRIX_GROUPS)

    @pytest.mark.parametrize(("group", "titles"), MATRIX_CRITERIA)
    def test_each_matrix_group_holds_its_criteria_in_order(self, group: str, titles: Tuple[str, ...]) -> None:
        assert self._titles(group) == titles

    def test_the_ambiguity_part_has_its_one_group(self) -> None:
        benchmark = self._benchmark()

        groups = [(group, benchmark.groups[group]) for group in benchmark.ambiguity_groups]

        assert groups == list(self.AMBIGUITY_GROUPS)

    @pytest.mark.parametrize(("group", "titles"), AMBIGUITY_CRITERIA)
    def test_each_ambiguity_group_holds_its_criteria_in_order(self, group: str, titles: Tuple[str, ...]) -> None:
        assert self._titles(group) == titles

    def test_the_measured_group_keeps_the_five_measures(self) -> None:
        criteria = [c for c in self._benchmark().criteria if c.group == self.MEASURED]

        assert [(c.id, c.head_to_head) for c in criteria] == [(measure, measure) for measure in self.MEASURES]

    def test_every_tool_of_the_benchmark_is_scored(self) -> None:
        benchmark = self._benchmark()

        assert tuple(contender.id for contender in benchmark.contenders) == self.SCORED
        assert [contender.id for contender in benchmark.contenders if not contender.scored] == []

    def test_every_tool_scored_has_a_cell_on_every_matrix_criterion(self) -> None:
        benchmark = self._benchmark()

        assert self._missing_cells(benchmark, self._other_tools(benchmark), benchmark.matrix_groups()) == []

    def test_every_tool_scored_has_a_cell_on_every_ambiguity_criterion(self) -> None:
        benchmark = self._benchmark()

        assert self._missing_cells(benchmark, self._other_tools(benchmark), benchmark.ambiguity_groups) == []

    def test_every_engine_cell_rests_on_a_published_page_or_a_roadmap_ticket(self) -> None:
        benchmark = self._benchmark()
        cells = [cell for cell in benchmark.cells if cell.contender == benchmark.engine]
        groups = [*benchmark.matrix_groups(), *benchmark.ambiguity_groups]
        tickets = json.loads(self.TICKET_GRAPH.read_text(encoding="utf-8"))["tickets"]

        unfounded = [
            (cell.criterion, cell.evidence) for cell in cells if not cell.evidence or not self._published(cell.evidence)
        ]
        untracked = [
            (cell.criterion, cell.words)
            for cell in cells
            if self.SHIPS in cell.words and not set(re.findall(self.TICKET, cell.words)).intersection(tickets)
        ]

        assert self._missing_cells(benchmark, [benchmark.engine], groups) == []
        assert unfounded == []
        assert [cell.criterion for cell in cells if cell.judgement and cell.score != "🟡"] == []
        assert untracked == []

    def test_every_tool_but_the_engine_has_a_profile_with_strengths_and_gaps(self) -> None:
        benchmark = self._benchmark()
        tools = [contender.id for contender in benchmark.scored() if contender.id != benchmark.engine]

        profiles = {tool: benchmark.profile(tool) for tool in tools}

        assert tools
        assert [t for t, p in profiles.items() if p is None or not p.strengths or not p.gaps] == []

    def test_the_guide_lists_contexts_and_combinations(self) -> None:
        benchmark = self._benchmark()
        known = {contender.id for contender in benchmark.contenders}

        assert benchmark.contexts
        assert benchmark.combinations
        assert [context.context for context in benchmark.contexts if not known.intersection(context.use)] == []
        assert [item.title for item in benchmark.combinations if not known.intersection(item.tools)] == []

    def test_the_weak_points_are_framed(self) -> None:
        weak = {need.id: need for need in self._benchmark().needs if need.weak_point}
        section = BenchmarkPage().section(self._page(), self.BETTER_FIT)

        assert [name for name in self.WEAK_POINTS if name not in weak] == []
        assert [name for name, need in weak.items() if not need.tools] == []
        assert [name for name, need in weak.items() if need.need not in section] == []

    def test_the_evidence_quotes_the_figures_of_simpleerp_s_phase_p0(self) -> None:
        values = {figure.id: figure.value for figure in self._benchmark().evidence}
        block = self._block("evidence")

        for figure, value in self.FIGURES:
            assert values.get(figure) == value
            assert value in block

    def test_every_source_was_read_from_the_third_of_december_to_the_page_date(self) -> None:
        benchmark = self._benchmark()
        sources = benchmark.every_source()

        outside = [s.url for s in sources if s.read is None or not self.FIRST_READ <= s.read <= benchmark.date]

        assert sources
        assert outside == []

    @pytest.mark.parametrize("framing", PRIVATE_FRAMINGS)
    def test_the_page_and_its_data_hold_no_private_framing(self, framing: str) -> None:
        for path in (self.PAGE, self.DATA):
            assert framing.lower() not in path.read_text(encoding="utf-8").lower(), path.name

    def test_the_page_and_its_data_hold_no_em_dash(self) -> None:
        for path in (self.PAGE, self.DATA):
            assert "\u2014" not in path.read_text(encoding="utf-8"), path.name

    @pytest.mark.parametrize(("section", "heading"), SUB_SECTIONS)
    def test_each_sub_section_sits_in_its_section(self, section: str, heading: str) -> None:
        lines = BenchmarkPage().section(self._page(), section).split("\n")

        assert heading in lines

    def test_a_pending_head_to_head_shows_no_image(self) -> None:
        if not self._result().pending():
            pytest.skip("The head-to-head is measured.")
        block = self._block("head-to-head")

        assert BenchmarkTable.PENDING in block
        assert "![" not in block
        assert list(self.CHART.glob("head-to-head*.svg")) == []

    def test_each_group_read_has_its_grid(self) -> None:
        benchmark = self._benchmark()
        matrix = benchmark.matrix_groups()
        groups = list(dict.fromkeys(c.group for c in benchmark.criteria if c.head_to_head is None))

        assert groups
        for group in groups:
            block = self._block("matrix" if group in matrix else "ambiguity")
            target = f"chart/grid-{group}.svg"
            assert target in re.findall(self.IMAGE, block)
            assert (self.FOLDER / target).is_file()

    def test_the_matrix_and_ambiguity_blocks_open_with_their_stacked_bars(self) -> None:
        for name in ("matrix", "ambiguity"):
            opening = self._block(name).split("\n")[0]

            assert opening.startswith("![")
            assert opening.endswith(f"](chart/{name}.svg)")

    def test_the_page_links_each_chart_once_with_no_theme_copy(self) -> None:
        page = self._page()
        written = BenchmarkChart().files(self._benchmark(), self._result())

        targets = re.findall(self.IMAGE, page)

        assert "#only-light" not in page
        assert "#only-dark" not in page
        assert written
        assert {name: targets.count(name) for name in written} == dict.fromkeys(written, 1)

    def test_no_chart_file_is_left_that_the_renderer_does_not_write(self) -> None:
        written = BenchmarkChart().files(self._benchmark(), self._result())

        assert {f"chart/{path.name}" for path in self.CHART.glob("*.svg")} == set(written)

    @pytest.mark.parametrize("path", CHART_FILES, ids=lambda path: path.name)
    def test_every_chart_reads_on_any_background(self, path: Path) -> None:
        root = ElementTree.parse(path).getroot()
        left, top, width, height = (float(value) for value in root.attrib["viewBox"].split())
        right, bottom = left + width, top + height
        background = next(element for element in root if self._local_name(element) not in self.UNDRAWN)
        shape: Dict[str, str] = background.attrib
        layout = LabelLayout()

        assert self._local_name(background) == "rect"
        assert float(shape.get("x", "0")) <= left + 1
        assert float(shape.get("y", "0")) <= top + 1
        assert float(shape.get("x", "0")) + float(shape["width"]) >= right - 1
        assert float(shape.get("y", "0")) + float(shape["height"]) >= bottom - 1
        assert re.fullmatch(self.COLOUR, shape.get("fill", "none"))
        assert float(shape.get("opacity", "1")) >= 1
        assert float(shape.get("fill-opacity", "1")) >= 1
        texts = [element for element in root.iter() if self._local_name(element) == "text"]
        assert texts
        boxes: List[Tuple[str, Tuple[float, float, float, float]]] = []
        for element in texts:
            words = "".join(element.itertext())
            size_px = int(element.attrib["font-size"])
            assert size_px >= LabelLayout.SIZE_PX_MIN, words
            assert "transform" not in element.attrib, words
            assert self._contrast(element.attrib["fill"], shape["fill"]) >= self.CONTRAST_MIN, words
            box = layout.box(
                float(element.get("x", "0")),
                float(element.get("y", "0")),
                words,
                size_px,
                element.get("text-anchor", "start"),
                0,
            )
            assert left <= box[0], words
            assert top <= box[1], words
            assert box[2] <= right, words
            assert box[3] <= bottom, words
            boxes.append((words, box))
        overlapping = [
            (first, second)
            for index, (first, first_box) in enumerate(boxes)
            for second, second_box in boxes[index + 1 :]
            if layout.overlap(first_box, second_box)
        ]
        assert overlapping == []

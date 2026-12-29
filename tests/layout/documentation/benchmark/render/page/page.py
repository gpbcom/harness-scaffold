from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.render.chart.chart import BenchmarkChart
from tests.layout.documentation.benchmark.render.evidence.evidence import EvidenceTable
from tests.layout.documentation.benchmark.render.fit.fit import FitLines
from tests.layout.documentation.benchmark.render.guide.guide import ToolGuide
from tests.layout.documentation.benchmark.render.table.table import BenchmarkTable
from tests.layout.documentation.benchmark.result.result import HeadToHeadResult


class BenchmarkPage:
    """The benchmark page: the blocks rendered from the data among the hand-written prose (REQ-T11-10).

    Attributes:
        BLOCKS (ClassVar[Tuple[str, ...]]): The rendered blocks, in the order of the page.
        BEGIN (ClassVar[str]): The line that opens a block.
        END (ClassVar[str]): The line that closes a block.
        SECTIONS (ClassVar[Tuple[str, ...]]): The headings of the page, in order.
        PAGE (ClassVar[str]): The name of the page file.
        FENCES (ClassVar[Tuple[str, ...]]): The marks that open fenced code.
        CHARTS (ClassVar[str]): The pattern of the chart files, from the benchmark folder.
        NO_AMBIGUITY (ClassVar[str]): What is said when no group is read for ambiguity.
        table (BenchmarkTable): The renderer of the tables.
        chart (BenchmarkChart): The renderer of the charts.
        guide (ToolGuide): The renderer of the guide by context and of the combinations.
        fit (FitLines): The renderer of the better-fit lines.
        evidence (EvidenceTable): The renderer of the figures behind the design.
    """

    BLOCKS: ClassVar[Tuple[str, ...]] = (
        "figures",
        "evidence",
        "head-to-head",
        "best-for",
        "contexts",
        "combinations",
        "matrix",
        "ambiguity",
        "coming-next",
        "tools",
        "better-fit",
        "sources",
    )
    BEGIN: ClassVar[str] = "<!-- benchmark:{name} -->"
    END: ClassVar[str] = "<!-- /benchmark:{name} -->"
    SECTIONS: ClassVar[Tuple[str, ...]] = (
        "What Harness-Scaffold does best",
        "The measured head-to-head",
        "Who is best for what",
        "The matrix by group",
        "Tool by tool",
        "Where others are a better fit",
        "The method",
        "The sources",
        "Install Harness-Scaffold",
    )
    PAGE: ClassVar[str] = "index.md"
    FENCES: ClassVar[Tuple[str, ...]] = ("```", "~~~")

    CHARTS: ClassVar[str] = "chart/*.svg"
    NO_AMBIGUITY: ClassVar[str] = "No group is read for ambiguity."

    def __init__(
        self,
        table: Optional[BenchmarkTable] = None,
        chart: Optional[BenchmarkChart] = None,
        guide: Optional[ToolGuide] = None,
        fit: Optional[FitLines] = None,
        evidence: Optional[EvidenceTable] = None,
    ) -> None:
        """Create the renderer.

        Args:
            table (Optional[BenchmarkTable]): The renderer of the tables.
            chart (Optional[BenchmarkChart]): The renderer of the charts.
            guide (Optional[ToolGuide]): The renderer of the guide by context and of the combinations.
            fit (Optional[FitLines]): The renderer of the better-fit lines.
            evidence (Optional[EvidenceTable]): The renderer of the figures behind the design.
        """
        self.table = table if table else BenchmarkTable()
        self.chart = chart if chart else BenchmarkChart(self.table)
        self.guide = guide if guide else ToolGuide()
        self.fit = fit if fit else FitLines()
        self.evidence = evidence if evidence else EvidenceTable()

    ############################
    # Internal Helpers Methods #
    ############################

    def _spans(self, lines: List[str]) -> Dict[str, Tuple[int, int]]:
        """Find the markers of each block.

        Args:
            lines (List[str]): The lines of the page.

        Returns:
            Dict[str, Tuple[int, int]]: The line of the opening and closing marker of each block.

        Raises:
            ValueError: If a marker is missing or duplicated, or the blocks are out of order.
        """
        spans: Dict[str, Tuple[int, int]] = {}
        previous = -1
        for name in self.BLOCKS:
            markers = (self.BEGIN.format(name=name), self.END.format(name=name))
            if any(lines.count(marker) != 1 for marker in markers):
                raise ValueError(f"Invalid block {name!r}. Must have each of its two markers once.")
            begin, end = (lines.index(marker) for marker in markers)
            if not previous < begin < end:
                raise ValueError(f"Invalid block {name!r}. Must be in the order {', '.join(self.BLOCKS)}.")
            spans[name] = (begin, end)
            previous = end
        return spans

    def _trimmed(self, lines: List[str]) -> str:
        """Join lines without the blank ones around them.

        Args:
            lines (List[str]): The lines.

        Returns:
            str: The text.
        """
        filled = [index for index, line in enumerate(lines) if line.strip()]
        return "\n".join(lines[filled[0] : filled[-1] + 1]) if filled else ""

    def _heading_lines(self, lines: List[str]) -> List[int]:
        """Find the second level headings outside fenced code.

        Args:
            lines (List[str]): The lines of the page.

        Returns:
            List[int]: The line of each heading.
        """
        found: List[int] = []
        fence = ""
        for index, line in enumerate(lines):
            stripped = line.strip()
            if fence:
                if stripped.startswith(fence) and not stripped.strip(fence[0]):
                    fence = ""
            elif stripped.startswith(self.FENCES):
                fence = stripped[: len(stripped) - len(stripped.lstrip(stripped[0]))]
            elif line.startswith("## "):
                found.append(index)
        return found

    def _image(self, chart: str, benchmark: Benchmark, result: HeadToHeadResult) -> str:
        """Write the image line of one chart.

        Args:
            chart (str): The chart.
            benchmark (Benchmark): The benchmark.
            result (HeadToHeadResult): The result of the head-to-head.

        Returns:
            str: The image line, its title as the text alternative.

        Raises:
            ValueError: If the chart is not one the page shows.
        """
        return f"![{self.chart.title(chart, benchmark, result)}](chart/{chart}.svg)"

    def _charted(self, chart: str, groups: List[str], benchmark: Benchmark, result: HeadToHeadResult) -> str:
        """Render some groups under the chart and the table of their stacked bars.

        Args:
            chart (str): The chart of the stacked bars.
            groups (List[str]): The ids of the groups.
            benchmark (Benchmark): The benchmark.
            result (HeadToHeadResult): The result of the head-to-head.

        Returns:
            str: The bars, then each titled group, its grid before its table when it has one.

        Raises:
            ValueError: If a group or the chart is unknown.
        """
        lines = [self._image(chart, benchmark, result), "", self.chart.bar.tally(benchmark, groups)]
        shown = self.chart.names(benchmark, result)
        for group in groups:
            lines.extend(["", f"**{benchmark.groups[group]}**", ""])
            grid = f"{self.chart.GRID_PREFIX}{group}"
            if grid in shown:
                lines.extend([self._image(grid, benchmark, result), ""])
            lines.append(self.table.group(benchmark, result, group))
        return "\n".join(lines)

    def _leftover(self, folder: Path, charts: Dict[str, str]) -> List[Path]:
        """List the chart files of a folder that the data no longer renders.

        Args:
            folder (Path): The benchmark folder.
            charts (Dict[str, str]): The charts rendered, by their path relative to the folder.

        Returns:
            List[Path]: The files left over, sorted.
        """
        return sorted(path for path in folder.glob(self.CHARTS) if path.relative_to(folder).as_posix() not in charts)

    ############################
    # Publicly Exposed Methods #
    ############################

    def blocks(self, text: str) -> Dict[str, str]:
        """Read the body of each block.

        Args:
            text (str): The page.

        Returns:
            Dict[str, str]: Each body without the blank lines around it, by block name.

        Raises:
            ValueError: If a marker is missing or duplicated, or the blocks are out of order.
        """
        lines = text.split("\n")
        return {name: self._trimmed(lines[begin + 1 : end]) for name, (begin, end) in self._spans(lines).items()}

    def body(self, name: str, benchmark: Benchmark, result: HeadToHeadResult) -> str:
        """Render the body of one block.

        Args:
            name (str): The name of the block.
            benchmark (Benchmark): The benchmark.
            result (HeadToHeadResult): The result of the head-to-head.

        Returns:
            str: The body.

        Raises:
            ValueError: If the name is not a block.
        """
        match name:
            case "figures":
                return self.table.figures(benchmark, result)
            case "evidence":
                return self.evidence.evidence(benchmark)
            case "head-to-head":
                table = self.table.head_to_head(benchmark, result)
                if result.pending():
                    return table
                return "\n".join([self._image(name, benchmark, result), "", table])
            case "best-for":
                return self.table.best_for(benchmark)
            case "contexts":
                return self.guide.contexts(benchmark)
            case "combinations":
                return self.guide.combinations(benchmark)
            case "matrix":
                return self._charted(name, benchmark.matrix_groups(), benchmark, result)
            case "ambiguity":
                if not benchmark.ambiguity_groups:
                    return self.NO_AMBIGUITY
                return self._charted(name, benchmark.ambiguity_groups, benchmark, result)
            case "coming-next":
                return self.table.coming_next(benchmark)
            case "tools":
                return self.table.tools(benchmark)
            case "better-fit":
                return self.fit.bullets(benchmark)
            case "sources":
                return self.table.sources(benchmark)
            case _:
                raise ValueError(f"Invalid block: {name!r}. Must be one of {', '.join(self.BLOCKS)}.")

    def render(self, text: str, benchmark: Benchmark, result: HeadToHeadResult) -> str:
        """Render every block of a page.

        Args:
            text (str): The page.
            benchmark (Benchmark): The benchmark.
            result (HeadToHeadResult): The result of the head-to-head.

        Returns:
            str: The page with the bodies replaced.

        Raises:
            ValueError: If a marker is missing or duplicated, or the blocks are out of order.
        """
        lines = text.split("\n")
        for name, (begin, end) in reversed(list(self._spans(lines).items())):
            lines[begin + 1 : end] = ["", *self.body(name, benchmark, result).split("\n"), ""]
        return "\n".join(lines)

    def hand(self, text: str) -> str:
        """Give the hand-written prose of a page.

        Args:
            text (str): The page.

        Returns:
            str: The page without the body of any block, the markers kept.

        Raises:
            ValueError: If a marker is missing or duplicated, or the blocks are out of order.
        """
        lines = text.split("\n")
        for begin, end in reversed(list(self._spans(lines).values())):
            del lines[begin + 1 : end]
        return "\n".join(lines)

    def headings(self, text: str) -> List[str]:
        """List the second level headings of a page.

        Args:
            text (str): The page.

        Returns:
            List[str]: The headings, those of fenced code left out.
        """
        lines = text.split("\n")
        return [lines[index][3:].strip() for index in self._heading_lines(lines)]

    def section(self, text: str, heading: str) -> str:
        """Give the lines of one section.

        Args:
            text (str): The page.
            heading (str): The heading, without its marks.

        Returns:
            str: The lines up to the next second level heading, empty when the section is absent.
        """
        lines = text.split("\n")
        found = self._heading_lines(lines)
        ends = [*found[1:], len(lines)]
        for start, end in zip(found, ends, strict=False):
            if lines[start][3:].strip() == heading:
                return "\n".join(lines[start + 1 : end])
        return ""

    def write(self, folder: Path, benchmark: Benchmark, result: HeadToHeadResult) -> List[Path]:
        """Rewrite the page and its charts, and delete the chart files left over.

        Args:
            folder (Path): The benchmark folder.
            benchmark (Benchmark): The benchmark.
            result (HeadToHeadResult): The result of the head-to-head.

        Returns:
            List[Path]: The files written, sorted.

        Raises:
            ValueError: If a marker of the page is missing or duplicated, or its blocks are out of order.
        """
        page = folder / self.PAGE
        texts = {page: self.render(page.read_text(encoding="utf-8"), benchmark, result)}
        charts = self.chart.files(benchmark, result)
        texts.update({folder / name: svg for name, svg in charts.items()})
        for path in self._leftover(folder, charts):
            path.unlink()
        for path, text in texts.items():
            path.parent.mkdir(exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
        return sorted(texts)

    def stale(self, folder: Path, benchmark: Benchmark, result: HeadToHeadResult) -> List[str]:
        """List what is no longer what the data renders.

        Args:
            folder (Path): The benchmark folder.
            benchmark (Benchmark): The benchmark.
            result (HeadToHeadResult): The result of the head-to-head.

        Returns:
            List[str]: The names of the stale blocks and chart files, sorted.

        Raises:
            ValueError: If a marker of the page is missing or duplicated, or its blocks are out of order.
        """
        written = self.blocks((folder / self.PAGE).read_text(encoding="utf-8"))
        stale = [name for name, body in written.items() if body != self.body(name, benchmark, result)]
        charts = self.chart.files(benchmark, result)
        for name, svg in charts.items():
            path = folder / name
            if not path.is_file() or path.read_text(encoding="utf-8") != svg:
                stale.append(name)
        stale.extend(path.relative_to(folder).as_posix() for path in self._leftover(folder, charts))
        return sorted(stale)

from __future__ import annotations

# Standard library imports
import datetime
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.cell import Cell
from tests.layout.documentation.benchmark.data.contender import Contender
from tests.layout.documentation.benchmark.data.criterion import Criterion
from tests.layout.documentation.benchmark.data.source import Source
from tests.layout.documentation.benchmark.render.profile.profile import ToolProfile
from tests.layout.documentation.benchmark.result.result import HeadToHeadResult
from tests.layout.documentation.benchmark.rule.order.order import ScoreOrder
from tests.layout.documentation.benchmark.schema.schema import BenchmarkFile


class BenchmarkTable:
    """The tables and lists of the benchmark page, rendered in Markdown (REQ-T11-10).

    Attributes:
        FIGURE_LABELS (ClassVar[Dict[str, str]]): The label of each key figure.
        PENDING (ClassVar[str]): What the head-to-head block says before the full run.
        MEASURES (ClassVar[Tuple[str, ...]]): The measures of the head-to-head, in the order shown.
        MEASURE_LABELS (ClassVar[Dict[str, str]]): The column heading of each measure.
        order (ScoreOrder): The order of the score symbols.
        profile (ToolProfile): Renders the profile of one tool.
    """

    FIGURE_LABELS: ClassVar[Dict[str, str]] = {
        "contenders": "Other tools scored",
        "criteria": "Criteria",
        "groups": "Groups of criteria",
        "sources": "Sources cited",
        "engine-top": "Criteria, measured ones apart, where Harness-Scaffold has the best score",
        "engine-sole-top": "Criteria, measured ones apart, where Harness-Scaffold alone has the best score",
    }
    PENDING: ClassVar[str] = (
        "The full run of the head-to-head has not been made: the result is pending and no score is shown."
    )
    MEASURES: ClassVar[Tuple[str, ...]] = (
        "tokens",
        "time-s",
        "person-minutes",
        "defects-after-merge",
        "ambiguities-found",
    )
    MEASURE_LABELS: ClassVar[Dict[str, str]] = {
        "tokens": "Tokens",
        "time-s": "Time (s)",
        "person-minutes": "Person's minutes",
        "defects-after-merge": "Defects after the merge",
        "ambiguities-found": "Ambiguities found",
    }

    def __init__(self, profile: Optional[ToolProfile] = None) -> None:
        """Create the renderer.

        Args:
            profile (Optional[ToolProfile]): The renderer of the profiles, a new one when ``None``.
        """
        self.order = ScoreOrder()
        self.profile = profile if profile else ToolProfile()

    ############################
    # Internal Helpers Methods #
    ############################

    def _row(self, cells: List[str]) -> str:
        """Write one row of a table.

        Args:
            cells (List[str]): The text of each cell.

        Returns:
            str: The row, each cell on one line with its pipes escaped.
        """
        return "| " + " | ".join(" ".join(cell.splitlines()).replace("|", "\\|") for cell in cells) + " |"

    def _table(self, header: List[str], rows: List[List[str]]) -> str:
        """Write a table.

        Args:
            header (List[str]): The heading of each column.
            rows (List[List[str]]): The cells of each row.

        Returns:
            str: The header, the separator and the rows.
        """
        separator = self._row(["---"] * len(header))
        return "\n".join([self._row(header), separator, *(self._row(row) for row in rows)])

    def _sourced(self, benchmark: Benchmark) -> List[Source]:
        """List every source of the contenders and the cells, which the key figure counts.

        Args:
            benchmark (Benchmark): The benchmark.

        Returns:
            List[Source]: The sources, repeats included.
        """
        owners: List[List[Source]] = [contender.sources for contender in benchmark.contenders]
        owners += [cell.sources for cell in benchmark.cells]
        return [source for sources in owners for source in sources]

    def _bullet(self, url: str, read: Optional[datetime.date], vendor: bool) -> str:
        """Write the bullet of one source.

        Args:
            url (str): The address of the page.
            read (Optional[datetime.date]): The day the page was read.
            vendor (bool): Whether the maker of the contender published it.

        Returns:
            str: The bullet.
        """
        day = f"read {read.isoformat()}" if read else "read on an unknown date"
        mark = " (vendor)" if vendor else ""
        return f"- [{url}]({url}), {day}{mark}"

    def _measure(self, result: HeadToHeadResult, contender: str, measure: str) -> str:
        """Write one measure of one contender.

        Args:
            result (HeadToHeadResult): The result of the head-to-head.
            contender (str): The contender.
            measure (str): The id of the measure.

        Returns:
            str: Its spread on each sample, or the cell of the result without one.
        """
        spreads = [
            f"{sample}: {median} ({low} to {high})"
            for name, sample, measured, median, low, high, _ in result.spreads
            if name == contender and measured == measure
        ]
        if spreads:
            return "; ".join(spreads)
        return result.cell(measure, contender) or result.NOT_MEASURED

    def _matrix_cell(
        self, benchmark: Benchmark, result: HeadToHeadResult, contender: Contender, criterion: Criterion
    ) -> str:
        """Write one cell of the matrix.

        Args:
            benchmark (Benchmark): The benchmark.
            result (HeadToHeadResult): The result of the head-to-head.
            contender (Contender): The contender.
            criterion (Criterion): The criterion.

        Returns:
            str: The measure of the result, the score and its words, ``unscored`` or an unknown mark.
        """
        if criterion.head_to_head and contender.id in result.contenders():
            if result.pending():
                return "pending"
            return result.cell(criterion.head_to_head, contender.id) or result.NOT_MEASURED
        cell: Optional[Cell] = benchmark.cell(contender.id, criterion.id)
        if cell:
            text = f"{cell.score} {cell.words}"
            if contender.id == benchmark.engine and cell.evidence:
                return f"{text} ([evidence]({cell.evidence}))"
            return text
        return "unscored" if contender.id == benchmark.engine else "❔"

    def _best(self, benchmark: Benchmark, group: str) -> str:
        """Name the scored contenders that are on top of the most criteria of a group.

        Args:
            benchmark (Benchmark): The benchmark.
            group (str): The id of the group.

        Returns:
            str: Their names, or ``none`` without a compared score.
        """
        tops = [
            contender
            for criterion in benchmark.criteria
            if criterion.group == group and not criterion.head_to_head
            for contender in self.order.top(benchmark, criterion.id)
        ]
        if not tops:
            return "none"
        most = max(tops.count(contender) for contender in set(tops))
        return ", ".join(contender.name for contender in benchmark.scored() if tops.count(contender.id) == most)

    ############################
    # Publicly Exposed Methods #
    ############################

    def figure(self, benchmark: Benchmark, result: HeadToHeadResult, figure: str) -> int:
        """Count one key figure.

        Args:
            benchmark (Benchmark): The benchmark.
            result (HeadToHeadResult): The result of the head-to-head.
            figure (str): The id of the figure.

        Returns:
            int: The count.

        Raises:
            ValueError: If the id is not a key figure.
        """
        if figure not in BenchmarkFile.FIGURES:
            raise ValueError(f"Invalid figure: {figure!r}. Must be one of {', '.join(BenchmarkFile.FIGURES)}.")
        tops = [
            self.order.top(benchmark, criterion.id) for criterion in benchmark.criteria if not criterion.head_to_head
        ]
        counts: Dict[str, int] = {
            "contenders": len([item for item in benchmark.scored() if item.id != benchmark.engine]),
            "criteria": len(benchmark.criteria),
            "groups": len(benchmark.groups),
            "sources": len({source.url for source in self._sourced(benchmark)}),
            "engine-top": len([top for top in tops if benchmark.engine in top]),
            "engine-sole-top": len([top for top in tops if top == [benchmark.engine]]),
        }
        return counts[figure]

    def figures(self, benchmark: Benchmark, result: HeadToHeadResult) -> str:
        """Render the key figures.

        Args:
            benchmark (Benchmark): The benchmark.
            result (HeadToHeadResult): The result of the head-to-head.

        Returns:
            str: The date and version, then the table of the figures.
        """
        rows = [
            [self.FIGURE_LABELS[figure], str(self.figure(benchmark, result, figure))]
            for figure in benchmark.key_figures
        ]
        line = f"Sources read on {benchmark.date.isoformat()}. Version scored: {benchmark.engine_version}."
        return f"{line}\n\n{self._table(['Key figure', 'Value'], rows)}"

    def head_to_head(self, benchmark: Benchmark, result: HeadToHeadResult) -> str:
        """Render the measured head-to-head.

        Args:
            benchmark (Benchmark): The benchmark.
            result (HeadToHeadResult): The result of the head-to-head.

        Returns:
            str: The versions alone while pending, the measures of each contender otherwise.
        """
        if result.pending():
            rows = [[contender, version] for contender, version in result.versions.items()]
            return f"{self.PENDING}\n\n{self._table(['Contender', 'Version'], rows)}"
        header = ["Contender", "Version", *(self.MEASURE_LABELS[measure] for measure in self.MEASURES)]
        rows = [
            [contender, version, *(self._measure(result, contender, measure) for measure in self.MEASURES)]
            for contender, version in result.versions.items()
        ]
        return self._table(header, rows)

    def best_for(self, benchmark: Benchmark) -> str:
        """Render who is best for what.

        Args:
            benchmark (Benchmark): The benchmark.

        Returns:
            str: The table of the best scored contenders of each group.
        """
        rows = [[title, self._best(benchmark, group)] for group, title in benchmark.groups.items()]
        return self._table(["Group", "Best scored"], rows)

    def group(self, benchmark: Benchmark, result: HeadToHeadResult, group: str) -> str:
        """Render the table of one group alone.

        Args:
            benchmark (Benchmark): The benchmark.
            result (HeadToHeadResult): The result of the head-to-head.
            group (str): The id of the group.

        Returns:
            str: One row per scored contender, one column per criterion of the group.

        Raises:
            ValueError: If the group is unknown.
        """
        if group not in benchmark.groups:
            raise ValueError(
                f"Invalid group: {group!r}. "  # noqa: E501
                "Must be the id of a group of the benchmark."
            )
        criteria = [criterion for criterion in benchmark.criteria if criterion.group == group]
        header = ["Tool", *(criterion.title for criterion in criteria)]
        rows = [
            [item.name, *(self._matrix_cell(benchmark, result, item, criterion) for criterion in criteria)]
            for item in benchmark.scored()
        ]
        return self._table(header, rows)

    def matrix(self, benchmark: Benchmark, result: HeadToHeadResult) -> str:
        """Render the matrix, one table per matrix group.

        Args:
            benchmark (Benchmark): The benchmark.
            result (HeadToHeadResult): The result of the head-to-head.

        Returns:
            str: The titled tables, in the order of the groups.
        """
        return "\n\n".join(
            f"**{benchmark.groups[group]}**\n\n{self.group(benchmark, result, group)}"
            for group in benchmark.matrix_groups()
        )

    def tools(self, benchmark: Benchmark) -> str:
        """Render each tool but the engine.

        Args:
            benchmark (Benchmark): The benchmark.

        Returns:
            str: The sections of the tools, in file order, each with its profile when it has one.
        """
        sections: List[str] = []
        for contender in benchmark.contenders:
            if contender.id == benchmark.engine:
                continue
            bullets = [self._bullet(source.url, source.read, source.vendor) for source in contender.sources]
            lines = [
                f"### {contender.name}",
                "",
                f"Made by {contender.maker}. Version read: {contender.version}.",
                "",
                contender.summary,
                "",
                *bullets,
            ]
            section = "\n".join(lines).rstrip("\n")
            profile = self.profile.describe(benchmark, contender.id)
            sections.append(f"{section}\n\n{profile}" if profile else section)
        return "\n\n".join(sections)

    def coming_next(self, benchmark: Benchmark) -> str:
        """Render what is coming next.

        Args:
            benchmark (Benchmark): The benchmark.

        Returns:
            str: The table of the capabilities, or ``None.`` without one.
        """
        if not benchmark.coming_next:
            return "None."
        rows = [[title, ticket] for title, ticket in benchmark.coming_next]
        return self._table(["Capability", "Roadmap ticket"], rows)

    def sources(self, benchmark: Benchmark) -> str:
        """Render every source once.

        Args:
            benchmark (Benchmark): The benchmark.

        Returns:
            str: One bullet per address, sorted by address.
        """
        sourced = benchmark.every_source()
        bullets: List[str] = []
        for url in sorted({source.url for source in sourced}):
            same = [source for source in sourced if source.url == url]
            read = max((source.read for source in same if source.read), default=None)
            bullets.append(self._bullet(url, read, any(source.vendor for source in same)))
        return "\n".join(bullets)

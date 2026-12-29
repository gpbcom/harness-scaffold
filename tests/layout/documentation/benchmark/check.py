from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, List, Tuple

# First-party imports
from tests.e2e.benchmark.claim.claim import ClaimCheck
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.render.page.page import BenchmarkPage
from tests.layout.documentation.benchmark.result.result import HeadToHeadResult
from tests.layout.documentation.benchmark.rule.evidence.evidence import CellEvidence
from tests.layout.documentation.benchmark.rule.fit.fit import BetterFit
from tests.layout.documentation.benchmark.rule.link.link import PrivateLink
from tests.layout.documentation.benchmark.rule.measure.measure import MeasuredRow
from tests.layout.documentation.benchmark.rule.only.only import OnlyClaim
from tests.layout.documentation.benchmark.rule.prose.prose import HandProse
from tests.layout.documentation.benchmark.schema.schema import BenchmarkFile


class BenchmarkCheck:
    """The check of the published benchmark, every rule of REQ-T11-10 criterion 20.

    Attributes:
        FOLDER (ClassVar[str]): The folder of the benchmark, from the root of the repository.
        DATA (ClassVar[str]): The name of the data file in that folder.
        RESULT (ClassVar[str]): The result of the head-to-head, from the root of the repository.
        FIT_SECTION (ClassVar[str]): The heading of the section that says where others are a better fit.
        root (Path): The root of the repository.
    """

    FOLDER: ClassVar[str] = "docs/benchmark"
    DATA: ClassVar[str] = "benchmark.yaml"
    RESULT: ClassVar[str] = "docs/head-to-head/result.md"
    FIT_SECTION: ClassVar[str] = "Where others are a better fit"

    def __init__(self, root: Path) -> None:
        """Keep the root of the repository.

        Args:
            root (Path): The root of the repository.
        """
        self.root = root

    ############################
    # Internal Helpers Methods #
    ############################

    def _read(self) -> Tuple[Benchmark, HeadToHeadResult, str]:
        """Read the data, the result and the page.

        Returns:
            Tuple[Benchmark, HeadToHeadResult, str]: The benchmark, the result and the text of the page.

        Raises:
            ValueError: If one of the three breaks its format.
        """
        folder = self.root / self.FOLDER
        benchmark = BenchmarkFile(folder / self.DATA).read()
        result = HeadToHeadResult(self.root / self.RESULT)
        text = (folder / BenchmarkPage.PAGE).read_text(encoding="utf-8")
        BenchmarkPage().blocks(text)
        return benchmark, result, text

    def _cells(self, benchmark: Benchmark) -> List[str]:
        """List the problems of the sources, their dates and the evidence.

        Args:
            benchmark (Benchmark): The benchmark.

        Returns:
            List[str]: The prefixed problems, rule by rule.
        """
        evidence = CellEvidence()
        return [
            *(f"source: {item}" for item in evidence.unsourced(benchmark)),
            *(f"date: {item}" for item in evidence.undated(benchmark)),
            *(f"late: {item}" for item in evidence.late(benchmark)),
            *(f"evidence: {item}" for item in evidence.unproven(benchmark, self.root / self.FOLDER)),
        ]

    def _rendered(self, benchmark: Benchmark, result: HeadToHeadResult, text: str) -> List[str]:
        """List the problems of the measured rows, the rendered files and the headings.

        Args:
            benchmark (Benchmark): The benchmark.
            result (HeadToHeadResult): The result of the head-to-head.
            text (str): The page.

        Returns:
            List[str]: The prefixed problems, rule by rule.
        """
        page = BenchmarkPage()
        problems = [f"measure: {item}" for item in MeasuredRow().differ(benchmark, result)]
        problems.extend(f"stale: {item}" for item in page.stale(self.root / self.FOLDER, benchmark, result))
        headings = page.headings(text)
        if headings != list(BenchmarkPage.SECTIONS):
            problems.append(f"section: {', '.join(headings)}")
        return problems

    def _claimed(self, benchmark: Benchmark, text: str) -> List[str]:
        """List the problems of what the page claims.

        Args:
            benchmark (Benchmark): The benchmark.
            text (str): The page.

        Returns:
            List[str]: The prefixed problems, rule by rule.
        """
        page = BenchmarkPage()
        section = page.section(text, self.FIT_SECTION)
        return [
            *(f"only: {item}" for item in OnlyClaim().shared(page.hand(text), benchmark)),
            *(f"fit: {item}" for item in BetterFit().uncovered(section, benchmark)),
        ]

    def _linked(self, benchmark: Benchmark, result: HeadToHeadResult) -> List[str]:
        """List the links of the page, the data file and the charts that a reader cannot open.

        Args:
            benchmark (Benchmark): The benchmark.
            result (HeadToHeadResult): The result of the head-to-head.

        Returns:
            List[str]: The prefixed problems, file by file.
        """
        folder = self.root / self.FOLDER
        names = [BenchmarkPage.PAGE, self.DATA, *BenchmarkPage().chart.files(benchmark, result)]
        link = PrivateLink(self.root)
        return [
            f"link: {item}"
            for path in (folder / name for name in names)
            if path.is_file()
            for item in link.private(path, path.read_text(encoding="utf-8"))
        ]

    ############################
    # Publicly Exposed Methods #
    ############################

    def problems(self) -> List[str]:
        """List every problem of the page, its data, its charts and the result of the head-to-head.

        Returns:
            List[str]: Each problem prefixed by its rule, the schema problem alone when a file cannot be read.
        """
        try:
            benchmark, result, text = self._read()
        except ValueError as error:
            return [f"schema: {error}"]
        return [
            *self._cells(benchmark),
            *self._rendered(benchmark, result, text),
            *self._claimed(benchmark, text),
            *self._linked(benchmark, result),
            *(f"prose: {item}" for item in HandProse().slips(BenchmarkPage().hand(text))),
            *(f"claim: {item}" for item in ClaimCheck(self.root).claims(None)),
        ]

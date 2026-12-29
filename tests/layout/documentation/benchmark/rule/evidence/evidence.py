from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, List, Tuple

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.cell import Cell
from tests.layout.documentation.benchmark.data.source import Source


class CellEvidence:
    """The rules of the sources, their dates and the engine's evidence (REQ-T11-10).

    Attributes:
        JUDGED (ClassVar[str]): The only score a judgement may give the engine.
        REPOSITORY (ClassVar[str]): The address of a file of the repository the site does not publish.
    """

    JUDGED: ClassVar[str] = "🟡"
    REPOSITORY: ClassVar[str] = "https://github.com/gpbcom/harness-scaffold/blob/develop/"

    ############################
    # Internal Helpers Methods #
    ############################

    def _sources(self, benchmark: Benchmark) -> List[Tuple[str, Source]]:
        """List every source of the benchmark with its owner.

        Args:
            benchmark (Benchmark): The benchmark.

        Returns:
            List[Tuple[str, Source]]: The owner and source, contenders first, then cells.
        """
        owned = [(f"contender {item.id}", source) for item in benchmark.contenders for source in item.sources]
        return owned + [
            (f"{cell.contender}/{cell.criterion}", source) for cell in benchmark.cells for source in cell.sources
        ]

    def _proven(self, cell: Cell, folder: Path) -> bool:
        """Tell whether a cell of the engine is proven.

        Args:
            cell (Cell): The cell.
            folder (Path): The folder of the benchmark page.

        Returns:
            bool: True when its evidence resolves and a judgement gives the judged score.

        Notes:
            - The evidence, its fragment dropped, is a page of ``folder.parent`` the site publishes, so not a
              ``README.md``, or ``REPOSITORY`` followed by a path of the repository, ``folder.parents[1]``.
        """
        if cell.judgement and cell.score != self.JUDGED:
            return False
        target = (cell.evidence or "").split("#", 1)[0]
        if target.startswith(self.REPOSITORY):
            root = folder.resolve().parents[1]
            linked = (root / target[len(self.REPOSITORY) :]).resolve()
            return linked != root and linked.is_relative_to(root) and linked.exists()
        if not target or Path(target).is_absolute():
            return False
        page = (folder / target).resolve()
        return page.is_file() and page.name != "README.md" and page.is_relative_to(folder.resolve().parent)

    ############################
    # Publicly Exposed Methods #
    ############################

    def unsourced(self, benchmark: Benchmark) -> List[str]:
        """List the contenders and cells, the engine's left out, that rest on nothing.

        Args:
            benchmark (Benchmark): The benchmark.

        Returns:
            List[str]: ``contender <id>`` and ``<contender>/<criterion>``, sorted.
        """
        contenders = [
            f"contender {item.id}"
            for item in benchmark.contenders
            if item.id != benchmark.engine and (not item.sources or not item.version)
        ]
        cells = [
            f"{cell.contender}/{cell.criterion}"
            for cell in benchmark.cells
            if cell.contender != benchmark.engine and not cell.sources
        ]
        return sorted(contenders + cells)

    def undated(self, benchmark: Benchmark) -> List[str]:
        """List the sources that state no day of reading.

        Args:
            benchmark (Benchmark): The benchmark.

        Returns:
            List[str]: ``<owner> <url>`` for each, sorted.
        """
        return sorted(f"{owner} {source.url}" for owner, source in self._sources(benchmark) if source.read is None)

    def late(self, benchmark: Benchmark) -> List[str]:
        """List the sources read after the date of the benchmark.

        Args:
            benchmark (Benchmark): The benchmark.

        Returns:
            List[str]: ``<owner> <url>`` for each, sorted.
        """
        return sorted(
            f"{owner} {source.url}"
            for owner, source in self._sources(benchmark)
            if source.read is not None and source.read > benchmark.date
        )

    def unproven(self, benchmark: Benchmark, folder: Path) -> List[str]:
        """List the cells of the engine that nothing proves.

        Args:
            benchmark (Benchmark): The benchmark.
            folder (Path): The folder of the benchmark page.

        Returns:
            List[str]: ``<engine>/<criterion>`` for each, sorted.
        """
        return sorted(
            f"{cell.contender}/{cell.criterion}"
            for cell in benchmark.cells
            if cell.contender == benchmark.engine and not self._proven(cell, folder)
        )

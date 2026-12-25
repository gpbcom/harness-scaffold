from __future__ import annotations

# Standard library imports
import os
import shutil
from concurrent.futures import ThreadPoolExecutor
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.docs.graph_drawer import GraphDrawer
from bootstrap_harness.docs.models.exceptions import SEReadmeGraphifyFailed
from bootstrap_harness.docs.readme_checker import ReadmeChecker
from bootstrap_harness.docs.readme_sources import ReadmeSources


class MilestoneGraphs:
    """Draws every README graph of the repository at once, when a phase ends (TKT-29, L-144).

    Attributes:
        GRAPH_TOOL (str): The tool the graphs are drawn with.
        README (str): The name of a folder's README.
        WORKERS_MAX (int): The most graphs drawn at once.
        sources (ReadmeSources): The folders and the code files of the tree.
        drawer (GraphDrawer): Draws a folder's graph with the pinned graphify.
        checker (ReadmeChecker): Tells a missing or stale graph from the digest of its sources.
        workers (int): How many graphs are drawn at once.
        logger (Logger): Logger instance.

    Notes:
        - **No ticket draws a graph**: plans, workers, hooks, ``integrate``, ``finish``, ``refresh``, ``checks.py``
          and the pre-commit step leave every ``.graphify/`` as it is, and ``finish`` commits none. Drawn at each
          ticket, a graph left stray edits in every ticket home and its README paragraph conflicted between the
          tickets running at once. So the graphs go stale during a phase, and ``readmes.py graph --all`` draws them
          here once, for the whole repository, when the phase ends (issue-run's step 7).
        - The folders are every README folder of the shape, and every other folder that already shows a graph
          beside its README, such as ``tests/e2e``.
        - **Only a missing or stale graph is drawn**: a fresh one holds the bytes graphify would draw, and the README
          paragraph that names its most connected nodes is still right. For each graph drawn, its most connected
          nodes are given, from which that paragraph is written again.
        - The ``.graphify/`` of a folder that has no README any more, or no code, is removed: no README shows it, and
          no ticket commits the removal of a graph.
        - A failed drawing is reported, and the other graphs are still drawn. Without ``uvx`` nothing is drawn.
        - **The graphs are drawn several at once, the largest first**, so the run ends about when its largest graph
          is drawn. One by one, P6's run of 2026-12-24 drew every other folder in 38 minutes, then
          ``src/hscaffold``'s 36,599 nodes in 77 more, past the limit its caller gave it. Each graphify draws on one
          thread (``GraphDrawer.PINNED_MATHS``), so ``workers`` is half the processors, ``WORKERS_MAX`` at most. The
          lines keep the order of the folders, whichever graph is done first.
        - Each graphify run is stopped past a time that grows with its graph (``GraphDrawer``): the command never
          hangs, so its caller gives it no limit of its own.
    """

    GRAPH_TOOL: ClassVar[str] = "uvx"
    README: ClassVar[str] = "README.md"
    WORKERS_MAX: ClassVar[int] = 4

    def __init__(
        self,
        sources: Optional[ReadmeSources] = None,
        drawer: Optional[GraphDrawer] = None,
        checker: Optional[ReadmeChecker] = None,
        workers: Optional[int] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the drawing of every graph.

        Args:
            sources (Optional[ReadmeSources]): The tree to draw from. Defaults to the repository that holds the harness.
            drawer (Optional[GraphDrawer]): Draws the graphs. Defaults to one on the same tree.
            checker (Optional[ReadmeChecker]): Tells a stale graph. Defaults to one on the same tree.
            workers (Optional[int]): How many graphs are drawn at once. Defaults to half the processors, one at
                least and ``WORKERS_MAX`` at most.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.sources = sources if sources else ReadmeSources(logger=self.logger)
        self.drawer = drawer if drawer else GraphDrawer(self.sources, logger=self.logger)
        self.checker = checker if checker else ReadmeChecker(self.sources, logger=self.logger)
        half = (os.cpu_count() or 2) // 2
        self.workers = workers if workers else max(1, min(self.WORKERS_MAX, half))

    ############################
    # Internal Helpers Methods #
    ############################

    def _drawn_folders(self, names: List[str]) -> List[str]:
        """Return the folders that hold a graph.

        Args:
            names (List[str]): The files of the tree.

        Returns:
            List[str]: The folder of each ``.graphify/graph.svg`` of the tree, sorted.
        """
        suffix = f"/{ReadmeSources.GRAPH_SVG}"
        folders = sorted(name[: -len(suffix)] for name in names if name.endswith(suffix))
        self.logger.debug("%d folders hold a graph.", len(folders))
        return folders

    def _remove(self, folder: str, why: str) -> str:
        """Remove the graph folder of a folder that no README shows.

        Args:
            folder (str): The folder, relative to the root.
            why (str): Why its graph goes.

        Returns:
            str: The line that says so.
        """
        shutil.rmtree(self.sources.root / folder / ReadmeSources.GRAPH_FOLDER, ignore_errors=True)
        self.logger.info("Removed the graph of %s: %s.", folder, why)
        return f"{folder}/{ReadmeSources.GRAPH_FOLDER}: removed, {why}"

    def _size(self, files: List[str]) -> int:
        """Measure the code of a folder, which the time its graph takes grows with.

        Args:
            files (List[str]): The source files of the folder.

        Returns:
            int: The bytes graphify is given.
        """
        size = sum(len(self.sources.content(name)) for name in files)
        self.logger.debug("%d files hold %d bytes of code.", len(files), size)
        return size

    def _draw_one(self, folder: str) -> Tuple[List[str], List[str]]:
        """Draw the graph of one folder, on a worker of its own.

        Args:
            folder (str): The folder, relative to the root.

        Returns:
            Tuple[List[str], List[str]]: Its lines (drawn, with its most connected nodes), or its failure.
        """
        try:
            drawn = self.drawer.draw_graph(folder)
        except SEReadmeGraphifyFailed as error:
            self.logger.warning("The graph of %s was not drawn (%s).", folder, type(error).__name__)
            return [], [f"{folder}: graphify failed, so its graph is not drawn.\n{error}"]
        lines = [f"{folder}: drawn"]
        if drawn.most_connected:
            lines.append(f"  most connected: {', '.join(drawn.most_connected)}")
        self.logger.debug("Wrote the lines of the graph of %s.", folder)
        return lines, []

    ############################
    # Publicly Exposed Methods #
    ############################

    def folders(self) -> List[str]:
        """Return every folder whose graph is drawn: the README folders, and the others that show a graph.

        Returns:
            List[str]: The folders relative to the root, sorted.
        """
        names = self.sources.tracked()
        shown = [
            folder for folder in self._drawn_folders(names) if (self.sources.root / folder / self.README).is_file()
        ]
        folders = sorted({*self.sources.readme_folders(), *shown})
        self.logger.debug("%d folders have a graph to draw.", len(folders))
        return folders

    def draw(self) -> Tuple[List[str], List[str]]:
        """Draw every missing or stale graph of the repository, and remove the graphs no README shows.

        Returns:
            Tuple[List[str], List[str]]: One line per folder (drawn with its most connected nodes, fresh, without
            code, or its graph removed), and one line per graph that could not be drawn, in the folders' order.
        """
        if not shutil.which(self.GRAPH_TOOL):
            self.logger.warning("%s is missing: no graph is drawn.", self.GRAPH_TOOL)
            return [], [f"{self.GRAPH_TOOL} is not installed: no graph is drawn."]
        names = self.sources.tracked()
        lines = [
            self._remove(folder, "its folder has no README")
            for folder in self._drawn_folders(names)
            if not (self.sources.root / folder / self.README).is_file()
        ]
        known: Dict[str, Tuple[List[str], List[str]]] = {}
        sizes: Dict[str, int] = {}
        order = self.folders()
        for folder in order:
            files = self.sources.sources(folder, names)
            graph = self.sources.root / folder / ReadmeSources.GRAPH_SVG
            if not files:
                gone = self._remove(folder, "its folder holds no code") if graph.is_file() else f"{folder}: no code"
                known[folder] = ([gone], [])
            elif not self.checker.graph_problems(folder, files):
                known[folder] = ([f"{folder}: fresh"], [])
            else:
                sizes[folder] = self._size(files)
        largest = sorted(sizes, key=lambda folder: (-sizes[folder], folder))
        self.logger.info("Drawing %d graphs, %d at once, the largest first.", len(largest), self.workers)
        with ThreadPoolExecutor(max_workers=self.workers) as pool:
            known.update(zip(largest, pool.map(self._draw_one, largest), strict=True))
        failures: List[str] = []
        for folder in order:
            lines += known[folder][0]
            failures += known[folder][1]
        drawn = sum(1 for line in lines if line.endswith(": drawn"))
        self.logger.info("Drew %d graphs, %d failed.", drawn, len(failures))
        return lines, failures

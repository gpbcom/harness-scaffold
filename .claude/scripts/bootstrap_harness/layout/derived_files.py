from __future__ import annotations

# Standard library imports
import shutil
import subprocess
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Iterable, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.docs.graph_drawer import GraphDrawer
from bootstrap_harness.docs.models.exceptions import SEReadmeGraphifyFailed
from bootstrap_harness.docs.readme_checker import ReadmeChecker
from bootstrap_harness.docs.readme_sources import ReadmeSources
from bootstrap_harness.layout.model_importer_areas import ModelImporterAreas
from bootstrap_harness.layout.python_formatter import PythonFormatter


class DerivedFiles:
    """The files the harness writes from the code, which belong to no ticket (TKT-16, TKT-29, D576).

    Attributes:
        IMPORTERS (str): The map of each module of ``erp_models`` to the packages that import it.
        IMPORTERS_WRITER (str): The command that writes it.
        MODELS_SOURCE (str): The source folder of ``erp_models``, without which there is no map to write.
        PROJECT_MARKERS (Tuple[str, ...]): The files that make a folder a project of its own, never a container.
        GRAPH_TOOL (str): The tool the graphs are drawn with.
        WRITER_TIMEOUT_S (int): How long writing the map may take.
        containers (Dict[str, List[str]]): The container folders of each tree read, read once per tree.
        graphs (Dict[str, Tuple[bytes, List[str]]]): The graphs drawn by this instance, by folder and digest of their
            sources (``GraphDrawer.drawn``), so that a graph drawn once is never drawn again from the same sources.
        formatter (PythonFormatter): Formats the changed Python files with the locked ruff.
        logger (Logger): Logger instance.

    Notes:
        - **Two kinds of files are derived**: ``backend/models/importers.yaml``, and the graph (``.graphify/``) of each
          container folder, a folder whose README sits above other READMEs and that holds no project of its own
          (``backend``, ``backend/services``, ``backend/shared``, ``frontend``, ``frontend/packages``, ``infra``,
          ``packs``). Every ticket that changes code below a container makes its graph stale, and every ticket that
          changes an import of ``erp_models`` makes the map stale: owned by tickets, they would hold every ticket of
          the shared checkout behind one file lock.
        - So they belong to no ticket: no plan holds them, ``integrate`` never applies nor records them from a
          hand-off and redraws them in the shared checkout instead, ``checks.py`` redraws them in its clean tree, and
          ``finish`` commits them redrawn from the ticket's own files, as it does the lock files.
        - A container's README text stays a file of the ticket that changes it: only its graph is derived.
        - **``refresh`` also tidies the ticket's own files**, so that the verifier and the reviewer never spend a
          round on them: it formats the changed Python files with the locked ruff (``PythonFormatter``), and redraws
          the stale graph of every README folder above a changed file, a project's as well as a container's. Those
          files stay the ticket's own (``is_derived`` and ``stale_containers`` are unchanged), but ``finish`` commits
          them as they are rewritten in its clean tree. ``git commit-tree``, which ``finish`` commits with, runs no
          git hook: the pre-commit step (``tidy_staged.py``) does the same work for a commit made with
          ``git commit``.
        - A missing tool (``ruff``, or ``uvx`` for graphify), a failed run or a failed drawing is a note, never a
          failure: CI's ``ruff format --check`` and README test still refuse an unformatted file or a stale graph.
        - **A graph is drawn once per instance and sources** (``graphs``, L-142): ``finish`` and ``refresh`` draw their
          graphs in temporary trees before they take ``finish.lock`` (``BranchRebuild.predraw``), and the same
          instance writes them from there under the lock.
    """

    IMPORTERS: ClassVar[str] = ModelImporterAreas.IMPORTERS
    IMPORTERS_WRITER: ClassVar[str] = ".github/scripts/models/importers.py"
    MODELS_SOURCE: ClassVar[str] = "backend/models/src"
    PROJECT_MARKERS: ClassVar[Tuple[str, ...]] = ("pyproject.toml", "package.json", "Chart.yaml", "Dockerfile")
    GRAPH_TOOL: ClassVar[str] = "uvx"
    WRITER_TIMEOUT_S: ClassVar[int] = 300

    def __init__(self, formatter: Optional[PythonFormatter] = None, logger: Optional[Logger] = None) -> None:
        """Create the derived files.

        Args:
            formatter (Optional[PythonFormatter]): Formats the changed Python files. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.containers: Dict[str, List[str]] = {}
        self.graphs: Dict[str, Tuple[bytes, List[str]]] = {}
        self.logger = logger if logger else getLogger(__name__)
        self.formatter = formatter if formatter else PythonFormatter(logger=self.logger)

    ############################
    # Internal Helpers Methods #
    ############################

    def _readme_folders(self, root: Path) -> List[str]:
        """Return the README folders of a tree, none when it is no git tree.

        Args:
            root (Path): The tree.

        Returns:
            List[str]: The folders whose README follows the shape.
        """
        try:
            return ReadmeSources(root, logger=self.logger).readme_folders()
        except (OSError, subprocess.CalledProcessError) as error:
            self.logger.debug("The READMEs of %s cannot be listed (%s).", root, type(error).__name__)
            return []

    def _write_importers(self, tree: Path) -> List[str]:
        """Write ``importers.yaml`` in a tree with the tree's own writer, and return the notes of a failure.

        Args:
            tree (Path): The tree.

        Returns:
            List[str]: A note when the writer failed, none when it wrote the map.
        """
        command = [sys.executable, self.IMPORTERS_WRITER, "write", "--root", str(tree)]
        try:
            result = subprocess.run(
                command, cwd=tree, capture_output=True, text=True, timeout=self.WRITER_TIMEOUT_S, check=False
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            self.logger.warning("%s was not written (%s).", self.IMPORTERS, type(error).__name__)
            return [f"{self.IMPORTERS} is not rewritten: {type(error).__name__}."]
        if result.returncode != 0:
            self.logger.warning("%s exited with %d.", self.IMPORTERS_WRITER, result.returncode)
            return [f"{self.IMPORTERS} is not rewritten: {self.IMPORTERS_WRITER} exited with {result.returncode}."]
        self.logger.info("Rewrote %s.", self.IMPORTERS)
        return []

    def _stale(self, tree: Path, folders: List[str]) -> List[str]:
        """Return the folders of a tree whose graph is missing or stale, from the digests of their sources.

        Args:
            tree (Path): The tree.
            folders (List[str]): The README folders to look at.

        Returns:
            List[str]: The folders whose graph must be drawn again, in the given order.

        Notes:
            Only the digests are computed: graphify never runs here.
        """
        if not folders:
            return []
        sources = ReadmeSources(tree, logger=self.logger)
        checker = ReadmeChecker(sources, logger=self.logger)
        names = sources.tracked()
        stale = [folder for folder in folders if checker.graph_problems(folder, sources.sources(folder, names))]
        self.logger.debug("%d of %d graphs are stale in %s.", len(stale), len(folders), tree)
        return stale

    def _redraw(self, tree: Path, folders: List[str]) -> Tuple[List[str], List[str]]:
        """Redraw the stale graphs of some README folders of a tree.

        Args:
            tree (Path): The tree.
            folders (List[str]): The README folders to look at.

        Returns:
            Tuple[List[str], List[str]]: The graphs redrawn, and a note for each graph left stale.
        """
        stale = self._stale(tree, folders)
        if not stale:
            self.logger.debug("No graph to redraw in %s.", tree)
            return [], []
        if not shutil.which(self.GRAPH_TOOL):
            self.logger.warning("%d graphs are stale and %s is missing.", len(stale), self.GRAPH_TOOL)
            return [], [
                f"the graph of {folder} is not redrawn: {self.GRAPH_TOOL} is not installed." for folder in stale
            ]
        drawn: List[str] = []
        notes: List[str] = []
        drawer = GraphDrawer(ReadmeSources(tree, logger=self.logger), drawn=self.graphs, logger=self.logger)
        for folder in stale:
            try:
                drawer.draw(folder)
            except SEReadmeGraphifyFailed as error:
                self.logger.warning("The graph of %s was not redrawn (%s).", folder, type(error).__name__)
                notes.append(f"the graph of {folder} is not redrawn: graphify failed.")
                continue
            drawn.append(folder)
        return drawn, notes

    ############################
    # Publicly Exposed Methods #
    ############################

    def container_folders(self, root: Path) -> List[str]:
        """Return the container folders of a tree: README folders above other README folders, with no project.

        Args:
            root (Path): The tree.

        Returns:
            List[str]: The folders relative to the root, sorted.

        Notes:
            The folders are read once per tree: ``plan_files`` asks for every ticket the start rule weighs.
        """
        key = str(root.resolve())
        if key not in self.containers:
            folders = self._readme_folders(root)
            self.containers[key] = sorted(
                folder
                for folder in folders
                if any(other.startswith(f"{folder}/") for other in folders)
                and not any((root / folder / marker).is_file() for marker in self.PROJECT_MARKERS)
                and not any((root / folder).glob("*.tf"))
            )
            self.logger.debug("Found %d container folders in %s.", len(self.containers[key]), key)
        return self.containers[key]

    def is_derived(self, name: str, containers: List[str]) -> bool:
        """Tell whether a file or a folder is a derived file: the importers map, or a container's graph.

        Args:
            name (str): The file or folder, relative to the root.
            containers (List[str]): The container folders of the tree.

        Returns:
            bool: True for a file that belongs to no ticket.
        """
        bare = name.strip().removeprefix("./").rstrip("/")
        if bare == self.IMPORTERS:
            self.logger.debug("%s is the importers map, a derived file.", bare)
            return True
        graphs = [f"{folder}/{ReadmeSources.GRAPH_FOLDER}" for folder in containers]
        derived = any(bare == graph or bare.startswith(f"{graph}/") for graph in graphs)
        self.logger.debug("%s is derived: %s.", bare, derived)
        return derived

    def owned(self, names: Iterable[str], root: Path) -> Set[str]:
        """Return the names a ticket may hold: every given name but the derived files.

        Args:
            names (Iterable[str]): Files and folders.
            root (Path): The tree whose container folders count.

        Returns:
            Set[str]: The names that are not derived.
        """
        listed = set(names)
        if not listed:
            self.logger.debug("No name to filter.")
            return listed
        containers = self.container_folders(root)
        kept = {name for name in listed if not self.is_derived(name, containers)}
        self.logger.debug("Kept %d of %d names that are not derived.", len(kept), len(listed))
        return kept

    def stale_containers(self, changed: Iterable[str], root: Path) -> List[str]:
        """Return the container folders above the changed files, whose graph the change may make stale.

        Args:
            changed (Iterable[str]): The files changed, relative to the root.
            root (Path): The tree.

        Returns:
            List[str]: The folders, sorted.
        """
        containers = self.container_folders(root)
        code = [name for name in changed if not self.is_derived(name, containers)]
        stale = sorted({folder for folder in containers for name in code if name.startswith(f"{folder}/")})
        self.logger.debug("%d container graphs may be stale.", len(stale))
        return stale

    def graph_folders(self, changed: Iterable[str], root: Path) -> List[str]:
        """Return every README folder above the changed files, a project's as well as a container's.

        Args:
            changed (Iterable[str]): The files changed, relative to the root, deleted ones included.
            root (Path): The tree.

        Returns:
            List[str]: The folders whose graph the change may make stale, sorted.

        Notes:
            The importers map and the files of a graph folder change no graph, so they are left out.
        """
        code = [
            name
            for name in changed
            if name != self.IMPORTERS and ReadmeSources.GRAPH_FOLDER not in name.split("/")[:-1]
        ]
        if not code:
            return []
        folders = self._readme_folders(root)
        above = sorted({folder for folder in folders for name in code if name.startswith(f"{folder}/")})
        self.logger.debug("%d README folders are above the changed files.", len(above))
        return above

    def stale_graphs(self, changed: Iterable[str], root: Path) -> List[str]:
        """Return the README folders above the changed files whose graph is missing or stale.

        Args:
            changed (Iterable[str]): The files changed, relative to the root, deleted ones included.
            root (Path): The tree.

        Returns:
            List[str]: The folders, sorted.

        Notes:
            Cheap: only the digests of the sources are computed, graphify never runs.
        """
        return self._stale(root, self.graph_folders(changed, root))

    def writes_importers(self, changed: Iterable[str], root: Path) -> bool:
        """Tell whether the changed files call for writing ``importers.yaml`` again in a tree.

        Args:
            changed (Iterable[str]): The files changed, relative to the root.
            root (Path): The tree.

        Returns:
            bool: True when a Python file changed and the tree holds ``erp_models`` and the writer.
        """
        python = any(name.endswith(".py") for name in changed)
        writes = python and (root / self.MODELS_SOURCE).is_dir() and (root / self.IMPORTERS_WRITER).is_file()
        self.logger.debug("The importers map is written again: %s.", writes)
        return writes

    def refresh(self, tree: Path, changed: Iterable[str], graphs: bool = True) -> Tuple[List[str], List[str]]:
        """Format the changed Python files and write the derived files and graphs they make stale, in a tree.

        Args:
            tree (Path): The tree: the shared checkout at ``integrate``, a clean tree at ``checks.py`` and ``finish``.
            changed (Iterable[str]): The files changed, relative to the tree.
            graphs (bool): Whether the stale graphs are redrawn too.

        Returns:
            Tuple[List[str], List[str]]: The files written that exist after it, relative to the tree, and the notes
            for the person.

        Notes:
            - The changed Python files are formatted first, since their bytes make the digest of the graphs.
            - Then ``importers.yaml`` is written again when a Python file changed, and the stale graph of every
              README folder above a changed file is redrawn.
            - ``integrate`` and ``follow-develop`` pass ``graphs=False``: a graph drawn there is made stale again by
              the next wave of any running ticket, and ``checks.py`` and ``finish`` redraw it in their clean trees
              (TKT-29, L-130).
        """
        names = list(changed)
        written, notes = self.formatter.format_files(tree, names)
        if self.writes_importers(names, tree):
            failed = self._write_importers(tree)
            notes += failed
            if not failed and (tree / self.IMPORTERS).is_file():
                written.append(self.IMPORTERS)
        drawn, left = self._redraw(tree, self.graph_folders(names, tree)) if graphs else ([], [])
        if not graphs:
            self.logger.debug("The graphs are left to the checks and the finish.")
        notes += left
        for folder in drawn:
            graph = tree / folder / ReadmeSources.GRAPH_FOLDER
            written += sorted(path.relative_to(tree).as_posix() for path in graph.iterdir() if path.is_file())
        self.logger.debug("Refreshed %d derived files, with %d notes.", len(written), len(notes))
        return written, notes

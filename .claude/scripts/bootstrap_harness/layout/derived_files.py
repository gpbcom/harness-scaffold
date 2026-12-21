from __future__ import annotations

# Standard library imports
import subprocess
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Iterable, List, Optional, Set, Tuple

# First-party imports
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
        WRITER_TIMEOUT_S (int): How long writing the map may take.
        containers (Dict[str, List[str]]): The container folders of each tree read, read once per tree.
        formatter (PythonFormatter): Formats the changed Python files with the locked ruff.
        logger (Logger): Logger instance.

    Notes:
        - **Two kinds of files are derived**: ``backend/models/importers.yaml``, and every file of a ``.graphify/``
          folder, the graph of a README folder. Every ticket that changes an import of ``erp_models`` makes the map
          stale, and every ticket that changes code makes the graphs above it stale: owned by tickets, they would hold
          every ticket of the shared checkout behind one file lock.
        - So they belong to no ticket: no plan holds them, ``integrate`` never applies nor records them from a
          hand-off, and ``finish`` never commits a graph. The map is written again in the shared checkout, in the
          clean tree of ``checks.py`` and in the one ``finish`` commits from, as the lock files are.
        - **No ticket draws a graph** (TKT-29, L-144): a graph is drawn only when a phase ends, for the whole
          repository (``readmes.py graph --all``), so a ticket leaves every graph as it is, and a stray edit of one in
          a ticket's home is never committed (``ReadmeSources.GRAPH_PATHSPEC``). Drawn at each ticket, the graphs left
          stray edits in every ticket home, their README paragraphs conflicted between tickets running at once, and a
          refresh held ``finish.lock`` more than 100 minutes drawing them (L-142).
        - A container folder is a README folder above other README folders that holds no project of its own
          (``backend``, ``frontend/packages``, ``infra``...): several tickets change its README, so no plan has to own
          it (``PlanSharedFiles``) and the planner is told so (``PlannerFacts``).
        - **``refresh`` also tidies the ticket's own files**, so that the verifier and the reviewer never spend a
          round on them: it formats the changed Python files with the locked ruff (``PythonFormatter``). Those files
          stay the ticket's own, but ``finish`` commits them as they are rewritten in its clean tree. ``git
          commit-tree``, which ``finish`` commits with, runs no git hook: the pre-commit step (``tidy_staged.py``)
          does the same work for a commit made with ``git commit``.
        - A missing tool (``ruff``), a failed run or a failed writer is a note, never a failure: CI's
          ``ruff format --check`` still refuses an unformatted file.
    """

    IMPORTERS: ClassVar[str] = ModelImporterAreas.IMPORTERS
    IMPORTERS_WRITER: ClassVar[str] = ".github/scripts/models/importers.py"
    MODELS_SOURCE: ClassVar[str] = "backend/models/src"
    PROJECT_MARKERS: ClassVar[Tuple[str, ...]] = ("pyproject.toml", "package.json", "Chart.yaml", "Dockerfile")
    WRITER_TIMEOUT_S: ClassVar[int] = 300

    def __init__(self, formatter: Optional[PythonFormatter] = None, logger: Optional[Logger] = None) -> None:
        """Create the derived files.

        Args:
            formatter (Optional[PythonFormatter]): Formats the changed Python files. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.containers: Dict[str, List[str]] = {}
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

    def is_graph(self, name: str) -> bool:
        """Tell whether a file or a folder is a README graph, or holds one: a ``.graphify/`` folder or one of its files.

        Args:
            name (str): The file or folder, relative to the root.

        Returns:
            bool: True for a ``.graphify/`` folder and every file in it, wherever it is.
        """
        bare = name.strip().removeprefix("./").rstrip("/")
        graph = ReadmeSources.GRAPH_FOLDER in bare.split("/")
        self.logger.debug("%s is a graph: %s.", bare, graph)
        return graph

    def is_derived(self, name: str) -> bool:
        """Tell whether a file or a folder is a derived file: the importers map, or a README graph.

        Args:
            name (str): The file or folder, relative to the root.

        Returns:
            bool: True for a file that belongs to no ticket.
        """
        bare = name.strip().removeprefix("./").rstrip("/")
        if bare == self.IMPORTERS:
            self.logger.debug("%s is the importers map, a derived file.", bare)
            return True
        return self.is_graph(bare)

    def owned(self, names: Iterable[str]) -> Set[str]:
        """Return the names a ticket may hold: every given name but the derived files.

        Args:
            names (Iterable[str]): Files and folders.

        Returns:
            Set[str]: The names that are not derived.
        """
        listed = set(names)
        if not listed:
            self.logger.debug("No name to filter.")
            return listed
        kept = {name for name in listed if not self.is_derived(name)}
        self.logger.debug("Kept %d of %d names that are not derived.", len(kept), len(listed))
        return kept

    def readme_folders_above(self, changed: Iterable[str], root: Path) -> List[str]:
        """Return every README folder above the changed files, a project's as well as a container's.

        Args:
            changed (Iterable[str]): The files changed, relative to the root, deleted ones included.
            root (Path): The tree.

        Returns:
            List[str]: The folders whose README the change may concern, sorted.

        Notes:
            The importers map and the files of a graph folder change no README, so they are left out.
        """
        code = [name for name in changed if not self.is_derived(name)]
        if not code:
            return []
        folders = self._readme_folders(root)
        above = sorted({folder for folder in folders for name in code if name.startswith(f"{folder}/")})
        self.logger.debug("%d README folders are above the changed files.", len(above))
        return above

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

    def refresh(self, tree: Path, changed: Iterable[str]) -> Tuple[List[str], List[str]]:
        """Format the changed Python files and write the derived files they make stale, in a tree.

        Args:
            tree (Path): The tree: the shared checkout at ``integrate``, a clean tree at ``checks.py`` and ``finish``.
            changed (Iterable[str]): The files changed, relative to the tree.

        Returns:
            Tuple[List[str], List[str]]: The files written that exist after it, relative to the tree, and the notes
            for the person.

        Notes:
            - The changed Python files are formatted first, then ``importers.yaml`` is written again when a Python file
              changed.
            - **No graph is drawn**, whatever changed: the graphs are drawn when the phase ends (TKT-29, L-144).
        """
        names = list(changed)
        written, notes = self.formatter.format_files(tree, names)
        if self.writes_importers(names, tree):
            failed = self._write_importers(tree)
            notes += failed
            if not failed and (tree / self.IMPORTERS).is_file():
                written.append(self.IMPORTERS)
        self.logger.debug("Refreshed %d derived files, with %d notes.", len(written), len(notes))
        return written, notes

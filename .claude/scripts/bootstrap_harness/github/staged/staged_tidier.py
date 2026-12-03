from __future__ import annotations

# Standard library imports
import shutil
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.docs.graph_drawer import GraphDrawer
from bootstrap_harness.docs.models.exceptions import SEReadmeGraphifyFailed
from bootstrap_harness.docs.readme_sources import ReadmeSources
from bootstrap_harness.github.staged.models.staged_tidy import StagedTidy
from bootstrap_harness.layout.derived_files import DerivedFiles


class StagedTidier:
    """The pre-commit step that formats the staged Python files and redraws the stale README graphs (TKT-13, TKT-29).

    Attributes:
        GRAPH_TOOL (str): The tool the graphs are drawn with.
        GRAPH_COMMAND (str): The command that redraws the graph of a folder by hand.
        FORMAT_COMMAND (str): The command that formats a file by hand.
        derived (DerivedFiles): Finds the README folders above the staged files and formats Python files.
        logger (Logger): Logger instance.

    Notes:
        - **Formatting and README graphs are right before every commit**, so that neither CI nor the verifier nor the
          reviewer spends a round on them.
        - A ticket's commit is built by ``ticket_tree.py finish`` with ``git commit-tree``, which runs no git hook:
          ``DerivedFiles.refresh`` does the same work in its clean tree. This step covers every commit made with
          ``git commit``, run by ``.githooks/pre-commit`` once the GitFlow rules let the commit through.
        - **It never stages work the person left unstaged.** A staged Python file that also has unstaged changes is
          judged on its staged content: when ruff would reformat it, the commit is refused with the way out. A stale
          graph whose folder has a code file with unstaged changes, or an untracked one, is refused the same way,
          since the graph would be drawn from the working copy. Every other staged Python file is formatted and
          staged again, and every other stale graph is redrawn and its ``.graphify/`` staged.
        - A missing ``ruff`` or ``uvx``, or a failed graphify, is a note and lets the commit through: CI checks the
          format and the graphs anyway.
    """

    GRAPH_TOOL: ClassVar[str] = "uvx"
    GRAPH_COMMAND: ClassVar[str] = "python3 .claude/scripts/docs/readmes.py graph --folder"
    FORMAT_COMMAND: ClassVar[str] = "uv run ruff format"

    def __init__(self, derived: Optional[DerivedFiles] = None, logger: Optional[Logger] = None) -> None:
        """Create the step.

        Args:
            derived (Optional[DerivedFiles]): The README folders and the formatter. Defaults to new ones.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.derived = derived if derived else DerivedFiles(logger=self.logger)

    ############################
    # Internal Helpers Methods #
    ############################

    def _git(self, root: Path, *args: str) -> str:
        """Run git in a work tree and return its output.

        Args:
            root (Path): The top of the work tree.
            *args (str): The git arguments.

        Returns:
            str: What git printed on stdout.
        """
        return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True).stdout

    def _names(self, root: Path, *args: str) -> List[str]:
        """Return the paths a git command lists with ``-z``.

        Args:
            root (Path): The top of the work tree.
            *args (str): The git arguments, ``-z`` included.

        Returns:
            List[str]: The paths, relative to the top.
        """
        return [name for name in self._git(root, *args).split("\0") if name]

    def _staged_content(self, root: Path, name: str) -> bytes:
        """Return the staged content of a file.

        Args:
            root (Path): The top of the work tree.
            name (str): The file, relative to the top.

        Returns:
            bytes: Its content in the index.
        """
        return subprocess.run(["git", "show", f":{name}"], cwd=root, capture_output=True, check=True).stdout

    def _dirty_code(self, root: Path, folder: str, dirty: Set[str]) -> List[str]:
        """Return the code files of a folder that have unstaged changes or are untracked.

        Args:
            root (Path): The top of the work tree.
            folder (str): The README folder.
            dirty (Set[str]): The files with unstaged changes and the untracked ones.

        Returns:
            List[str]: The sources of the folder's graph among them, a deleted code file included.
        """
        self.logger.debug("Looking for the dirty code files of %s.", folder)
        found = ReadmeSources(root, logger=self.logger).sources(folder, sorted(dirty))
        deleted = [
            name
            for name in sorted(dirty)
            if name.startswith(f"{folder}/")
            and name.endswith(ReadmeSources.CODE_SUFFIXES)
            and not (root / name).exists()
        ]
        return found + deleted

    def _tidy_python(self, root: Path, staged: List[str], dirty: Set[str]) -> Tuple[List[str], List[str], List[str]]:
        """Format the staged Python files that have no unstaged change, and judge the others.

        Args:
            root (Path): The top of the work tree.
            staged (List[str]): The staged files.
            dirty (Set[str]): The files with unstaged changes and the untracked ones.

        Returns:
            Tuple[List[str], List[str], List[str]]: The files formatted and staged again, the refusals and the notes.
        """
        formatter = self.derived.formatter
        python = formatter.python_files(root, staged)
        if not python:
            self.logger.debug("No staged Python file.")
            return [], [], []
        if formatter.tool(root) is None:
            self.logger.warning("%d staged Python files are not formatted: ruff is missing.", len(python))
            return [], [], ["the staged Python files are not formatted: ruff is not installed."]
        refusals: List[str] = []
        notes: List[str] = []
        for name in (name for name in python if name in dirty):
            verdict = formatter.needs_format(root, name, self._staged_content(root, name))
            if verdict is None:
                notes.append(f"{name} is not judged: ruff failed on its staged content.")
            elif verdict:
                refusals.append(
                    f"{name} is not formatted as staged and has unstaged changes: stage the whole file, "
                    f"or run {self.FORMAT_COMMAND} {name} and stage it."
                )
        formatted, left = formatter.format_files(root, [name for name in python if name not in dirty])
        if formatted:
            self._git(root, "add", "--", *formatted)
        self.logger.info("Formatted and staged %d files, refused %d.", len(formatted), len(refusals))
        return formatted, refusals, notes + left

    def _tidy_graphs(self, root: Path, staged: List[str], dirty: Set[str]) -> Tuple[List[str], List[str], List[str]]:
        """Redraw and stage the stale graphs of the README folders above the staged files.

        Args:
            root (Path): The top of the work tree.
            staged (List[str]): The staged files, deleted ones included.
            dirty (Set[str]): The files with unstaged changes and the untracked ones.

        Returns:
            Tuple[List[str], List[str], List[str]]: The folders redrawn, the refusals and the notes.
        """
        if not self._git(root, "ls-files", "--", f":(glob)**/{ReadmeSources.GRAPH_FOLDER}/*").strip():
            self.logger.debug("No README of the repository has a graph: none is drawn.")
            return [], [], []
        stale = self.derived.stale_graphs(staged, root)
        if not stale:
            self.logger.debug("No stale graph above the staged files.")
            return [], [], []
        refusals: List[str] = []
        drawable: List[str] = []
        for folder in stale:
            unstaged = self._dirty_code(root, folder, dirty)
            if unstaged:
                refusals.append(
                    f"the graph of {folder} is stale and {len(unstaged)} of its code files have unstaged changes "
                    f"or are untracked: stage them or set them aside, then run {self.GRAPH_COMMAND} {folder} "
                    f"and stage {folder}/{ReadmeSources.GRAPH_FOLDER}."
                )
            else:
                drawable.append(folder)
        if refusals:
            self.logger.info("Refused %d stale graphs: nothing is redrawn.", len(refusals))
            return [], refusals, []
        if not shutil.which(self.GRAPH_TOOL):
            self.logger.warning("%d graphs are stale and %s is missing.", len(drawable), self.GRAPH_TOOL)
            return (
                [],
                [],
                [f"the graph of {folder} is not redrawn: {self.GRAPH_TOOL} is not installed." for folder in drawable],
            )
        redrawn: List[str] = []
        notes: List[str] = []
        drawer = GraphDrawer(ReadmeSources(root, logger=self.logger), logger=self.logger)
        for folder in drawable:
            try:
                drawer.draw(folder)
            except SEReadmeGraphifyFailed as error:
                self.logger.warning("The graph of %s was not redrawn (%s).", folder, type(error).__name__)
                notes.append(f"the graph of {folder} is not redrawn: graphify failed.")
                continue
            self._git(root, "add", "--", f"{folder}/{ReadmeSources.GRAPH_FOLDER}")
            redrawn.append(folder)
        self.logger.info("Redrew and staged %d graphs.", len(redrawn))
        return redrawn, [], notes

    ############################
    # Publicly Exposed Methods #
    ############################

    def top(self, folder: Path) -> Path:
        """Return the top of the work tree a folder sits in.

        Args:
            folder (Path): The folder, such as the current one.

        Returns:
            Path: The top of its work tree.

        Raises:
            subprocess.CalledProcessError: When the folder is in no git work tree.
        """
        return Path(self._git(folder, "rev-parse", "--show-toplevel").strip())

    def tidy(self, root: Path) -> StagedTidy:
        """Format the staged Python files and redraw the stale graphs above the staged files, then stage them.

        Args:
            root (Path): The top of the work tree.

        Returns:
            StagedTidy: What was formatted and redrawn, what is refused and the notes.

        Notes:
            The graphs are looked at once the Python files are formatted, since their bytes make the digest, and
            only when no Python file is refused: a refused commit draws nothing.
        """
        staged = self._names(root, "diff", "--cached", "--name-only", "-z", "--no-renames")
        if not staged:
            self.logger.debug("Nothing is staged.")
            return StagedTidy([], [], [], [])
        dirty = set(self._names(root, "diff", "--name-only", "-z"))
        dirty |= set(self._names(root, "ls-files", "--others", "--exclude-standard", "-z"))
        formatted, refusals, notes = self._tidy_python(root, staged, dirty)
        if refusals:
            self.logger.info("Refused %d staged Python files.", len(refusals))
            return StagedTidy(formatted, [], refusals, notes)
        redrawn, refused, left = self._tidy_graphs(root, staged, dirty)
        return StagedTidy(formatted, redrawn, refused, notes + left)

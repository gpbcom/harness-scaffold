from __future__ import annotations

# Standard library imports
import os
import re
import shutil
import subprocess
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.hooks.touched.models.worker_worktree import WorkerWorktree


class WorkerChanges:
    """What a worker changed in its worktree, read with git, for the SubagentStop hook (TKT-13).

    Attributes:
        BASE_TREE_FILE (str): The marker of the git directory that holds the tree the worker started from.
        TICKET_FILE (str): The marker of the git directory that holds the ticket the worker started for.
        COMMIT_PATTERN (re.Pattern[str]): The subject of a task's commit, ``<ID> K<nn>:``, its task ``K`` and two or
            more digits.
        TESTS_PATTERN (re.Pattern[str]): A path in a test folder.
        NOT_FOUND_CODE (int): The exit code given when git cannot run.
        logger (Logger): Logger instance.

    Notes:
        - The worker's own changes are counted from the tree ``ticket_tree.py start`` recorded (``erp-base-tree``),
          so that the ticket's earlier waves, copied into the worktree, are not its own.
        - Trees are written through a temporary copy of the index, so that the worktree's own index never changes.
    """

    BASE_TREE_FILE: ClassVar[str] = "erp-base-tree"
    TICKET_FILE: ClassVar[str] = "erp-ticket"
    COMMIT_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"^(T\d{1,2}\.\d{2}) K\d{2,}:")
    TESTS_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"(^|/)(?:tests|e2e)/")
    NOT_FOUND_CODE: ClassVar[int] = 127

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader of the changes.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _branch_exists(self, top: Path, branch: str) -> bool:
        """Tell whether a local branch exists.

        Args:
            top (Path): The worktree.
            branch (str): The branch.

        Returns:
            bool: ``True`` when it exists.
        """
        return self.git(top, "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}")[0] == 0

    def _find_base(self, top: Path) -> Optional[str]:
        """Return the merge-base of ``HEAD`` with the ticket branch (``feature/<ID>``, TKT-15), else with develop.

        Notes:
            ``origin/develop`` stands for ``develop`` when the remote has it, as the local branch is never updated
            (TKT-24).

        Args:
            top (Path): The worktree.

        Returns:
            Optional[str]: The merge-base, or ``None`` when there is none.
        """
        _, subjects = self.git(top, "log", "--format=%s", "-n", "200")
        ticket = next((m.group(1) for m in map(self.COMMIT_PATTERN.match, subjects.splitlines()) if m), None)
        candidates = [f"feature/{ticket}", f"ticket/{ticket}"] if ticket else []
        branch = next((name for name in candidates if self._branch_exists(top, name)), "develop")
        if (
            branch == "develop"
            and self.git(top, "rev-parse", "--verify", "--quiet", "refs/remotes/origin/develop")[0] == 0
        ):
            branch = "origin/develop"
        elif not self._branch_exists(top, branch):
            self.logger.debug("The branch %s does not exist: there is no base.", branch)
            return None
        code, base = self.git(top, "merge-base", branch, "HEAD")
        if code != 0 or not base:
            self.logger.debug("The branch %s has no merge-base with HEAD.", branch)
            return None
        return base

    ############################
    # Publicly Exposed Methods #
    ############################

    def git(self, cwd: Path, *args: str) -> Tuple[int, str]:
        """Run a git command.

        Args:
            cwd (Path): The folder it runs in.
            *args (str): Its arguments.

        Returns:
            Tuple[int, str]: Its exit code and its standard output, stripped; 127 when git cannot run there.
        """
        try:
            result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=False)
        except (FileNotFoundError, NotADirectoryError):
            self.logger.debug("Git cannot run in %s.", cwd)
            return self.NOT_FOUND_CODE, ""
        return result.returncode, result.stdout.strip()

    def worktree_info(self, cwd: Path) -> Optional[WorkerWorktree]:
        """Return the linked worktree a folder is in.

        Args:
            cwd (Path): The folder.

        Returns:
            Optional[WorkerWorktree]: Its top and its git directory, or ``None`` in a main checkout or outside git.

        Notes:
            Git gives the common directory relative to the folder it runs in, not to the top: it is asked for as an
            absolute path, so that a sub-folder of the main checkout is not taken for a linked worktree.
        """
        code, top = self.git(cwd, "rev-parse", "--show-toplevel")
        if code != 0 or not top:
            return None
        _, git_dir = self.git(cwd, "rev-parse", "--absolute-git-dir")
        _, common = self.git(cwd, "rev-parse", "--path-format=absolute", "--git-common-dir")
        resolved_dir = Path(git_dir).resolve()
        if resolved_dir == Path(common).resolve():
            self.logger.debug("%s is no linked worktree.", top)
            return None
        return WorkerWorktree(Path(top), resolved_dir)

    def snapshot(self, top: Path) -> Optional[str]:
        """Return the tree of every file of the worktree, tracked or not, through a temporary copy of its index.

        Args:
            top (Path): The worktree.

        Returns:
            Optional[str]: The tree, or ``None`` when git could not write it.
        """
        code, real = self.git(top, "rev-parse", "--git-path", "index")
        if code != 0:
            return None
        real_index = Path(real) if Path(real).is_absolute() else top / real
        with tempfile.TemporaryDirectory() as folder:
            index = Path(folder) / "index"
            if real_index.is_file():
                shutil.copy2(real_index, index)
            env = {**os.environ, "GIT_INDEX_FILE": str(index)}
            added = subprocess.run(["git", "add", "-A"], cwd=top, env=env, capture_output=True, text=True, check=False)
            tree = subprocess.run(["git", "write-tree"], cwd=top, env=env, capture_output=True, text=True, check=False)
        if added.returncode != 0 or tree.returncode != 0:
            self.logger.debug("No tree of %s.", top)
            return None
        return tree.stdout.strip()

    def changed_files(self, top: Path, git_dir: Optional[Path] = None) -> List[str]:
        """Return the sorted, existing files the worker changed: since its start tree, else since the base.

        Args:
            top (Path): The worktree.
            git_dir (Optional[Path]): Its git directory, which may hold the start tree.

        Returns:
            List[str]: The files, relative to the worktree.
        """
        marker = git_dir / self.BASE_TREE_FILE if git_dir else None
        if marker is not None and marker.is_file():
            tree = self.snapshot(top)
            if tree:
                start = marker.read_text(encoding="utf-8").strip()
                names = self.git(top, "diff", "--name-only", start, tree)[1].splitlines()
                self.logger.debug("The worker changed files since its start tree: %d names.", len(names))
                return sorted(f for f in names if f and (top / f).exists())
        found = set()
        base = self._find_base(top)
        if base:
            found.update(self.git(top, "diff", "--name-only", base, "HEAD")[1].splitlines())
        entries = subprocess.run(
            ["git", "status", "--porcelain", "-z", "-uall"], cwd=top, capture_output=True, text=True, check=False
        ).stdout.split("\0")
        index = 0
        while index < len(entries):
            entry = entries[index]
            index += 1
            if len(entry) > 3:
                found.add(entry[3:])
                if entry[0] in "RC":
                    index += 1
        self.logger.debug("The worker changed %d files since the base.", len(found))
        return sorted(f for f in found if f and (top / f).exists())

    def other_task_files(self, top: Path, git_dir: Path, own: List[str]) -> Set[str]:
        """Return the files of the other tasks: in the tree the worker started from, not in ``HEAD``, nor its own.

        Args:
            top (Path): The worktree.
            git_dir (Path): Its git directory.
            own (List[str]): The worker's own files.

        Returns:
            Set[str]: The files of the other tasks, their tests included.

        Notes:
            - The tree the worker started from is the ticket's home: the ticket's earlier waves, and, in the shared
              main checkout, the work the other open tickets integrated there, uncommitted (TKT-16).
        """
        marker = git_dir / self.BASE_TREE_FILE
        if not marker.is_file():
            self.logger.debug("The worker has no start tree: no other task has files.")
            return set()
        names = self.git(top, "diff", "--name-only", "HEAD", marker.read_text(encoding="utf-8").strip())[1].splitlines()
        others = {name for name in names if name and name not in own}
        self.logger.debug("The other tasks have %d files.", len(others))
        return others

    def other_task_tests(self, top: Path, git_dir: Path, own: List[str]) -> Set[str]:
        """Return the test files of the ticket's other tasks: in the tree the worker started from, not in ``HEAD``.

        Args:
            top (Path): The worktree.
            git_dir (Path): Its git directory.
            own (List[str]): The worker's own files.

        Returns:
            Set[str]: The test files of the other tasks.

        Notes:
            Tests come first (TKT-4): a later task's tests fail until its implementation lands, so their failures
            belong to that task, never to this worker.
        """
        others = {name for name in self.other_task_files(top, git_dir, own) if self.TESTS_PATTERN.search(name)}
        self.logger.debug("The other tasks have %d test files.", len(others))
        return others

    def worker_ticket(self, git_dir: Path) -> str:
        """Return the ticket the worker started for (``ticket_tree.py start``).

        Args:
            git_dir (Path): The worker's git directory.

        Returns:
            str: The ticket ID, or an empty string.
        """
        path = git_dir / self.TICKET_FILE
        if not path.is_file():
            self.logger.debug("The worker has no ticket file.")
            return ""
        return path.read_text(encoding="utf-8").strip()

from __future__ import annotations

# Standard library imports
import os
import re
import shutil
import tempfile
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.check_commands import CheckCommands
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.checks.models.check_base import CheckBase
from bootstrap_harness.checks.models.exceptions import SECleanTreeError, SEDevelopConflictError
from bootstrap_harness.checks.trees.stale_pytest_runs import StalePytestRuns
from bootstrap_harness.checks.trees.worker_temps import WorkerTemps
from bootstrap_harness.layout.mergeable_files import MergeableFiles


class CleanTrees:
    """The clean worktrees the checks run in, each holding one ticket's own changes only (TKT-6, TKT-27).

    Attributes:
        TREE_PREFIX (str): The start of the name of every clean tree, followed by the id of the process that made it.
        CHECKS_FOLDER_SUFFIX (str): The end of the name of the folder, beside the main checkout, that holds the trees.
        UNNAMED_TREE_STALE_S (int): How long a tree whose name carries no process id may stay untouched.
        PYTEST_SUFFIX (str): The end of the name of the folder, beside a tree, where pytest keeps its files.
        GIT_WITHOUT_LFS (Tuple[str, ...]): git with its LFS filter turned off.
        BLOB_MODE (str): The mode of a merged file in the index.
        runner (CheckCommands): Runs git.
        repository (CheckRepository): Finds the main checkout.
        mergeable (MergeableFiles): Merges the files two tickets may both change.
        pytest_runs (StalePytestRuns): Sweeps the folders killed pytest runs left in ``/tmp/pytest-of-<user>``.
        workers (WorkerTemps): Names and sweeps the temporary folders of the worker worktrees.
        logger (Logger): Logger instance.

    Notes:
        - The trees are made on disk, in one folder beside the main checkout (``.<repository>-erp-checks``), never in
          ``/tmp``: ``/tmp`` is a tmpfs with a quota per user, which a few trees and their pytest files filled
          (2026-11-28).
        - A tree is named after the process that made it, so that a later run can tell a tree still in use from one a
          killed run left behind, and remove the latter (TKT-27).
        - Files stored in Git LFS are checked out as their pointers: no check reads an image.
        - The checks folder holds, too, the temporary folder of each worker worktree, ``worker-<name>-tmp``, which
          its commands use for ``TEMP``, ``TMP`` and ``TMPDIR`` (``worker_temp``, L-206).
        - A tree holds ``HEAD`` with the ticket's changes (``isolated_tree``), or, once ``origin/develop`` holds
          commits the shared branch lacks, those changes merged onto it as CI merges them (``develop_tree``).
    """

    TREE_PREFIX: ClassVar[str] = "erp-checks-"
    CHECKS_FOLDER_SUFFIX: ClassVar[str] = "-erp-checks"
    UNNAMED_TREE_STALE_S: ClassVar[int] = 3600
    PYTEST_SUFFIX: ClassVar[str] = "-pytest"
    BLOB_MODE: ClassVar[str] = "100644"
    GIT_WITHOUT_LFS: ClassVar[Tuple[str, ...]] = (
        "git",
        "-c",
        "filter.lfs.smudge=",
        "-c",
        "filter.lfs.process=",
        "-c",
        "filter.lfs.required=false",
    )

    def __init__(
        self,
        runner: Optional[CheckCommands] = None,
        repository: Optional[CheckRepository] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the clean trees.

        Args:
            runner (Optional[CheckCommands]): Runs git. Defaults to a new one.
            repository (Optional[CheckRepository]): Finds the main checkout. Defaults to one on ``runner``.
            logger (Optional[Logger]): Logger instance.
        """
        self.runner = runner if runner else CheckCommands()
        self.repository = repository if repository else CheckRepository(self.runner)
        self.mergeable = MergeableFiles()
        self.pytest_runs = StalePytestRuns()
        self.workers = WorkerTemps()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _root(self, root: Optional[Path]) -> Path:
        """Return the checkout given, or the repository of this package.

        Args:
            root (Optional[Path]): The checkout, if one is given.

        Returns:
            Path: The checkout.
        """
        return root if root is not None else self.repository.ROOT

    def _drop_empty_parents(self, tree: Path, target: Path) -> None:
        """Remove each folder a deleted file leaves empty, up to the root of the tree, which stays.

        Args:
            tree (Path): The root of the clean tree.
            target (Path): The file just deleted from the tree.
        """
        folder = target.parent
        while folder != tree and tree in folder.parents and not any(folder.iterdir()):
            folder.rmdir()
            self.logger.debug("Removed the empty folder %s from the clean tree.", folder.relative_to(tree))
            folder = folder.parent

    def _resolved(
        self, merged: str, conflicts: List[str], own: str, base: CheckBase, where: Path
    ) -> Tuple[List[str], str]:
        """Merge the conflicting files two tickets may both change, as ``finish`` will (TKT-16).

        Args:
            merged (str): The merged tree, which holds the conflicts.
            conflicts (List[str]): The conflicting files.
            own (str): The tree of the ticket's changes.
            base (CheckBase): The commits merged onto.
            where (Path): The checkout the changes are in.

        Returns:
            Tuple[List[str], str]: The conflicts left for a person, and the tree without the others.
        """
        contents: Dict[str, bytes] = {}
        for name in conflicts:
            versions = [self.mergeable.version(where, tree, name) for tree in (base.merge_base, own, base.develop)]
            content = self.mergeable.merge(name, *versions)
            if content is not None:
                contents[name] = content
        left = [name for name in conflicts if name not in contents]
        if left:
            self.logger.debug("%d conflicts are left for a person.", len(left))
            return left, merged
        with tempfile.TemporaryDirectory(dir=self.checks_folder(where)) as folder:
            env = {"GIT_INDEX_FILE": str(Path(folder) / "index")}
            self.runner.run(["git", "read-tree", merged], where, env)
            for name, content in contents.items():
                blob = Path(folder) / "blob"
                blob.write_bytes(content)
                code, sha = self.runner.run(["git", "hash-object", "-w", str(blob)], where)
                if code == 0:
                    entry = f"{self.BLOB_MODE},{sha.strip()},{name}"
                    code, _ = self.runner.run(["git", "update-index", "--add", "--cacheinfo", entry], where, env)
                if code != 0:
                    self.logger.warning("git could not write the merge of %s.", name)
                    return [name], merged
            code, tree = self.runner.run(["git", "write-tree"], where, env)
        self.logger.info("Merged %d files both sides added lines to.", len(contents))
        return ([], tree.strip()) if code == 0 else (conflicts, merged)

    def _merged_tree(self, changed: List[str], base: CheckBase, where: Path) -> str:
        """Return the git tree of ``HEAD`` with the given changes, merged onto ``origin/develop``.

        Args:
            changed (List[str]): The changed files.
            base (CheckBase): The commits to merge onto.
            where (Path): The checkout the changes are in.

        Returns:
            str: The merged tree's id.

        Raises:
            SEDevelopConflictError: When the changes and ``develop`` changed the same lines of a file.
            SECleanTreeError: When git cannot write either tree.

        Notes:
            ``git merge-tree --write-tree`` merges in git's object store only: no index, no checkout and no commit
            changes, as when GitHub builds the pull request's merge with ``develop``.
        """
        own = self.changes_tree(changed, where)
        if not own:
            self.logger.error("git could not write the tree of the ticket's changes.")
            raise SECleanTreeError("Could not write the tree of the ticket's changes for the checks.")
        code, out = self.runner.run(
            [
                "git",
                "merge-tree",
                "--write-tree",
                "--name-only",
                "--no-messages",
                f"--merge-base={base.merge_base}",
                own,
                base.develop,
            ],
            where,
        )
        lines = [line.strip() for line in out.splitlines() if line.strip()]
        if code == 1:
            conflicts, merged = self._resolved(lines[0], sorted(set(lines[1:])), own, base, where)
            if not conflicts:
                return merged
            self.logger.error("The ticket's changes conflict with origin/develop in %d files.", len(conflicts))
            raise SEDevelopConflictError(
                f"The ticket's changes do not merge onto origin/develop {base.develop[:12]}: {', '.join(conflicts)}.",
                conflicts,
            )
        if code != 0 or not lines:
            self.logger.error("git could not merge the ticket's changes onto origin/develop.")
            raise SECleanTreeError(f"Could not merge the ticket's changes onto origin/develop: {out}")
        return lines[0]

    ############################
    # Publicly Exposed Methods #
    ############################

    def checks_folder(self, root: Optional[Path] = None) -> Path:
        """Return the folder on disk where the checks make their clean trees, beside the main checkout, made if needed.

        Args:
            root (Optional[Path]): A checkout of the repository, ``ROOT`` by default.

        Returns:
            Path: ``<parent>/.<repository>-erp-checks/``.

        Notes:
            - One folder per repository, shared by its linked worktrees, and never in ``/tmp``, a tmpfs whose quota per
              user the trees and their pytest files filled (TKT-27).
            - A folder inside git's common directory (``.git/erp/checks/``) takes a worktree, but every folder under
              ``.git`` is inside a git directory for git: pytest's temporary folders, which sit beside the tree, would
              resolve every git command a test runs outside a repository of its own to the main repository's
              ``.git``.
        """
        main = self.repository.main_checkout(self._root(root))
        folder = main.parent / f".{main.name}{self.CHECKS_FOLDER_SUFFIX}"
        folder.mkdir(parents=True, exist_ok=True)
        self.logger.debug("The checks make their clean trees in %s.", folder)
        return folder

    def isolated_tree(self, changed: List[str], root: Optional[Path] = None, temp: Optional[Path] = None) -> Path:
        """Make a clean worktree of ``HEAD`` holding only the given changes of ``root``, and return its folder.

        Args:
            changed (List[str]): The changed files to copy into the tree.
            root (Optional[Path]): The checkout the changes are in, ``ROOT`` by default.
            temp (Optional[Path]): The folder to make the tree in, ``checks_folder`` by default.

        Returns:
            Path: The clean tree, which the caller removes with ``remove_tree``.

        Raises:
            SECleanTreeError: When git cannot make the worktree.

        Notes:
            - Every other ticket's uncommitted work stays out (L-22): each changed file is copied from ``root``, and a
              changed file that no longer exists there is deleted.
            - **A deleted or moved file leaves no empty folder**, as git keeps none: an empty ``backend/services``
              still matched the uv workspace glob ``backend/*`` and uv refused the workspace, which failed 17 checks
              of T1.37, a move of ``backend/services/<svc>/`` to ``backend/<svc>/`` (TKT-6).
            - The Git LFS filter is turned off for the checkout, so the tree holds the LFS pointers, not the images:
              downloading the tens of thousands of mock-up images of ``docs/specs/`` took minutes for every check
              round (TKT-6).
            - **A tree that cannot be made or filled leaves nothing** (TKT-27).
            - Each copy gets a fresh modification time, never the source's (``copy2``): a tool that judges freshness by
              time (the mypy cache) must see the copy as new, never reuse what it built from an older version.
            - A failure is logged at ``ERROR`` just before it is raised, and the caller reports it.
        """
        where = self._root(root)
        folder = temp if temp is not None else self.checks_folder(where)
        tree = Path(tempfile.mkdtemp(prefix=f"{self.TREE_PREFIX}{os.getpid()}-", dir=folder))
        code, out = self.runner.run(
            [*self.GIT_WITHOUT_LFS, "worktree", "add", "--detach", "--force", str(tree), "HEAD"], cwd=where
        )
        if code != 0:
            self.remove_tree(tree, where)
            self.logger.error("git could not make the clean worktree %s.", tree.name)
            raise SECleanTreeError(f"Could not make the clean worktree for the checks: {out}")
        try:
            for name in changed:
                source, target = where / name, tree / name
                if source.is_file():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy(source, target)
                elif target.is_file() or target.is_symlink():
                    target.unlink()
                    self._drop_empty_parents(tree, target)
        except BaseException:
            self.logger.error("The clean worktree %s could not be filled.", tree.name)
            self.remove_tree(tree, where)
            raise
        self.logger.debug("Made the clean worktree %s with %d changed files.", tree.name, len(changed))
        return tree

    def changes_tree(self, changed: List[str], root: Optional[Path] = None) -> str:
        """Return the git tree of ``HEAD`` with the given changes of ``root``, written on a temporary index.

        Args:
            changed (List[str]): The changed files.
            root (Optional[Path]): The checkout, ``ROOT`` by default.

        Returns:
            str: The tree's id, empty when git cannot write it.

        Notes:
            Nothing the person or an agent sees changes: the real index is never touched, and the temporary one lives
            beside the clean trees, on disk (TKT-27). The Git LFS filter is off, so that no file is sent through
            ``git-lfs``.
        """
        where = self._root(root)
        with tempfile.TemporaryDirectory(dir=self.checks_folder(where)) as folder:
            env = {"GIT_INDEX_FILE": str(Path(folder) / "index")}
            no_lfs = [*self.GIT_WITHOUT_LFS, "-c", "filter.lfs.clean="]
            self.runner.run(["git", "read-tree", "HEAD"], where, env)
            present = [name for name in changed if (where / name).is_file()]
            gone = [name for name in changed if not (where / name).is_file()]
            if present:
                self.runner.run([*no_lfs, "add", "-f", "--", *present], where, env)
            if gone:
                self.runner.run(["git", "rm", "--cached", "-q", "--ignore-unmatch", "--", *gone], where, env)
            code, tree = self.runner.run(["git", "write-tree"], where, env)
        self.logger.debug("Wrote the tree of %d changed files.", len(changed))
        return tree.strip() if code == 0 else ""

    def develop_tree(
        self, changed: List[str], base: CheckBase, root: Optional[Path] = None, temp: Optional[Path] = None
    ) -> Path:
        """Make a clean worktree of the given changes of ``root`` merged onto ``origin/develop``, and return its folder.

        Args:
            changed (List[str]): The changed files, merged with ``HEAD`` onto ``develop``.
            base (CheckBase): The commits to merge onto, ``develop`` holding commits ``HEAD`` lacks.
            root (Optional[Path]): The checkout the changes are in, ``ROOT`` by default.
            temp (Optional[Path]): The folder to make the tree in, ``checks_folder`` by default.

        Returns:
            Path: The clean tree, which the caller removes with ``remove_tree``.

        Raises:
            SEDevelopConflictError: When the changes do not merge onto ``develop``: nothing is left.
            SECleanTreeError: When git cannot make the worktree.

        Notes:
            - The tree is what CI checks: the shared branch's commit with the ticket's own changes, merged with
              ``origin/develop``, so that a rule merged on ``develop`` while the ticket ran fails it before its push
              (TKT-6). Every other ticket's uncommitted work stays out, as in ``isolated_tree``.
            - The worktree is detached at ``develop`` and its index and files are set to the merged tree with the LFS
              filter off; the ticket's changes are staged there, never committed.
            - **A tree that cannot be made or filled leaves nothing** (TKT-27).
        """
        where = self._root(root)
        merged = self._merged_tree(changed, base, where)
        folder = temp if temp is not None else self.checks_folder(where)
        tree = Path(tempfile.mkdtemp(prefix=f"{self.TREE_PREFIX}{os.getpid()}-", dir=folder))
        code, out = self.runner.run(
            [*self.GIT_WITHOUT_LFS, "worktree", "add", "--detach", "--force", "--no-checkout", str(tree), base.develop],
            cwd=where,
        )
        if code == 0:
            code, out = self.runner.run([*self.GIT_WITHOUT_LFS, "read-tree", "--reset", "-u", merged], cwd=tree)
        if code != 0:
            self.remove_tree(tree, where)
            self.logger.error("git could not make the clean worktree %s onto origin/develop.", tree.name)
            raise SECleanTreeError(f"Could not make the clean worktree for the checks onto origin/develop: {out}")
        self.logger.debug("Made the clean worktree %s onto origin/develop %s.", tree.name, base.develop[:12])
        return tree

    def pytest_temp(self, tree: Path) -> Path:
        """Return the folder beside a clean tree where pytest keeps its temporary files, removed with the tree.

        Args:
            tree (Path): The clean tree.

        Returns:
            Path: The folder, ``<tree>-pytest``.
        """
        return tree.with_name(tree.name + self.PYTEST_SUFFIX)

    def run_pytest_temp(self, root: Path) -> Path:
        """Return the folder where pytest keeps its temporary files for the checks of a tree that is no clean tree.

        Args:
            root (Path): The tree the checks run in: the main checkout, a ticket's home or a worker's worktree.

        Returns:
            Path: ``<checks folder>/erp-checks-<process id>-<tree name>-pytest``, of this run only.

        Notes:
            - **Never ``/tmp/pytest-of-<user>``**: every pytest of the machine shares it and keeps only its three newest
              folders, so the other tickets' checks deleted a long run's folder under it and 6520 of its tests failed
              to make their ``tmp_path`` (T3.11, T6.09, L-158).
            - Named after this process, like a clean tree, so that ``sweep_stale_trees`` removes the folder a killed
              run left (TKT-27); ``remove_run_pytest_temp`` removes it when the checks end.
        """
        folder = self.checks_folder(root) / f"{self.TREE_PREFIX}{os.getpid()}-{root.name}{self.PYTEST_SUFFIX}"
        self.logger.debug("pytest keeps the files of the checks of %s in %s.", root.name, folder.name)
        return folder

    def remove_run_pytest_temp(self, root: Path) -> None:
        """Remove the folder ``run_pytest_temp`` names for a tree, once its checks have ended.

        Args:
            root (Path): The tree the checks ran in.
        """
        folder = self.run_pytest_temp(root)
        shutil.rmtree(folder, ignore_errors=True)
        self.logger.debug("Removed pytest's folder %s.", folder.name)

    def worker_temp(self, worktree: Path) -> Path:
        """Return the temporary folder of a worker worktree, in the checks folder beside its checkout, made if needed.

        Args:
            worktree (Path): The worker worktree, ``<main>/.claude/worktrees/<name>``.

        Returns:
            Path: ``<parent>/.<main>-erp-checks/worker-<name>-tmp``.

        Notes:
            - Every command a worker runs in its worktree takes it for ``TEMP``, ``TMP`` and ``TMPDIR``
              (``TempRedirect``), so that pytest's base temporary folder and every other tool's scratch files leave
              ``/tmp`` (TKT-27, L-206).
        """
        folder = self.workers.folder(self.checks_folder(worktree.parents[2]), worktree)
        folder.mkdir(parents=True, exist_ok=True)
        self.logger.debug("The worker worktree %s keeps its temporary files in %s.", worktree.name, folder.name)
        return folder

    def remove_worker_temp(self, worktree: Path) -> None:
        """Remove the temporary folder of a worker worktree, once the worktree is removed.

        Args:
            worktree (Path): The worker worktree.
        """
        folder = self.workers.folder(self.checks_folder(worktree.parents[2]), worktree)
        shutil.rmtree(folder, ignore_errors=True)
        self.logger.debug("Removed the temporary folder %s.", folder.name)

    def sweep_worker_temps(self, root: Optional[Path] = None) -> List[Path]:
        """Remove the temporary folder of every worker worktree that is gone, and return them (TKT-27, L-206).

        Args:
            root (Optional[Path]): A checkout of the repository, ``ROOT`` by default.

        Returns:
            List[Path]: The folders removed.

        Notes:
            - It never fails a run: a checks folder that cannot be made or read is a warning, and nothing is removed.
        """
        try:
            main = self.repository.main_checkout(self._root(root))
            checks = self.checks_folder(main)
        except OSError as error:
            self.logger.warning("The workers' temporary folders cannot be swept (%s).", type(error).__name__)
            return []
        return self.workers.sweep(checks, main)

    def remove_tree(self, tree: Path, root: Optional[Path] = None) -> None:
        """Remove a worktree made by ``isolated_tree``, whatever its state, with pytest's temporary files beside it.

        Args:
            tree (Path): The clean tree.
            root (Optional[Path]): The checkout it was made from, ``ROOT`` by default.

        Notes:
            - Its git commands are the runner's cleanup (``tidy``), so that a run cut by its deadline still removes
              its tree (TKT-27, L-201).
        """
        where = self._root(root)
        self.runner.tidy(["git", "worktree", "remove", "--force", str(tree)], cwd=where)
        shutil.rmtree(tree, ignore_errors=True)
        shutil.rmtree(self.pytest_temp(tree), ignore_errors=True)
        self.runner.tidy(["git", "worktree", "prune"], cwd=where)
        self.logger.debug("Removed the clean worktree %s.", tree.name)

    def process_alive(self, pid: int) -> bool:
        """Tell whether a process with this id is running.

        Args:
            pid (int): The process id.

        Returns:
            bool: True when it runs, or when it exists and belongs to another user.
        """
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            self.logger.debug("The process %d is gone.", pid)
            return False
        except PermissionError:
            self.logger.debug("The process %d belongs to another user.", pid)
            return True
        self.logger.debug("The process %d runs.", pid)
        return True

    def stale_tree(self, tree: Path) -> bool:
        """Tell whether a clean tree was left by a run that is gone.

        Args:
            tree (Path): The clean tree.

        Returns:
            bool: True when its process ended, or, for a tree whose name carries no process id, when it is old.
        """
        match = re.match(rf"{re.escape(self.TREE_PREFIX)}(\d+)-", tree.name)
        if match:
            return not self.process_alive(int(match.group(1)))
        self.logger.debug("The tree %s carries no process id: its age tells.", tree.name)
        return time.time() - tree.stat().st_mtime > self.UNNAMED_TREE_STALE_S

    def sweep_stale_trees(self, root: Optional[Path] = None, temp: Optional[Path] = None) -> List[Path]:
        """Remove the clean trees that killed runs of the checks left behind, and return them (TKT-27).

        Args:
            root (Optional[Path]): A checkout of the repository, ``ROOT`` by default.
            temp (Optional[Path]): The folder to look in, ``checks_folder`` by default.

        Returns:
            List[Path]: The trees removed.

        Notes:
            A run removes its own tree when it ends, but a run killed before that (a command timeout) cannot; the next
            run removes it, and prunes git's list of worktrees, before it makes its own. A tree still in use by a
            running process is kept. It sweeps, too, the folders that ended or killed pytest runs, the ones a worker
            types in its worktree included, left in ``/tmp/pytest-of-<user>`` (``StalePytestRuns``, L-204), and the
            temporary folders of the worker worktrees that are gone (``sweep_worker_temps``, L-206).
        """
        where = self._root(root)
        folder = temp if temp is not None else self.checks_folder(where)
        trees = [
            tree
            for tree in sorted(folder.glob(f"{self.TREE_PREFIX}*"))
            if tree.is_dir() and not tree.name.endswith(self.PYTEST_SUFFIX)
        ]
        removed = [tree for tree in trees if self.stale_tree(tree)]
        orphans = [
            temp_folder
            for temp_folder in sorted(folder.glob(f"{self.TREE_PREFIX}*{self.PYTEST_SUFFIX}"))
            if not temp_folder.with_name(temp_folder.name.removesuffix(self.PYTEST_SUFFIX)).exists()
            and self.stale_tree(temp_folder)
        ]
        for orphan in orphans:
            shutil.rmtree(orphan, ignore_errors=True)
        for tree in removed:
            self.remove_tree(tree, where)
        self.runner.run(["git", "worktree", "prune"], cwd=where)
        self.pytest_runs.sweep()
        self.sweep_worker_temps(where)
        if removed or orphans:
            self.logger.info("Removed %d stale clean trees and %d orphan pytest folders.", len(removed), len(orphans))
        return removed

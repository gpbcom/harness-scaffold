from __future__ import annotations

# Standard library imports
import shutil
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.trees.clean_trees import CleanTrees
from bootstrap_harness.layout.derived_files import DerivedFiles
from bootstrap_harness.tickets.tree.git.git_trees import GitTrees
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError


class LockRebuilder:
    """The lock files a ticket's commit holds, rebuilt from the ticket's own tree, never the shared checkout's (TKT-5).

    Attributes:
        LOCK_FILES (Tuple[Tuple[str, Tuple[str, ...], Tuple[str, ...]], ...]): Each lock file, the files whose change
            calls for rebuilding it, and the command that rebuilds it.
        LOCK_TIMEOUT_S (int): How long one rebuild may take.
        TAIL_LINES (int): How many lines of a failed rebuild's output the error quotes.
        notes (List[str]): The notes for the person, in the order they arise: the command prints them on stderr.
        git (TicketGit): Runs git.
        trees (GitTrees): Writes the trees.
        clean_trees (CleanTrees): The verifier's clean trees, which hold the ticket's own files.
        derived (DerivedFiles): The files that belong to no ticket, redrawn in the same clean tree.
        logger (Logger): Logger instance.

    Notes:
        - **Several tickets share the main checkout (TKT-16)**, so its ``uv.lock`` and ``pnpm-lock.yaml`` hold every
          running ticket's changes at once: committed as they are, they carry another ticket's half-built package, or
          miss the ticket's own (T0.03, T0.05, T0.10, T0.12).
        - Each lock is rebuilt in a clean tree of ``HEAD`` holding only the ticket's own files (``uv lock``,
          ``pnpm install --lockfile-only``), and its content is returned for the commit; the shared checkout's lock is
          left as it is, for the other tickets.
        - A missing ``uv`` or ``pnpm`` leaves the lock as it is, with a note (TKT-24).
        - The clean tree is the verifier's (``bootstrap_harness.checks``), as the done check makes it.
        - **The derived files are rebuilt the same way** (TKT-16, TKT-29, D576): ``backend/models/importers.yaml`` and
          the graphs of the container folders the ticket's files sit under belong to no ticket, so they are written
          again in the clean tree and committed from there, never from the shared checkout.
        - **The ticket's own files are tidied there too**: the changed Python files are formatted with the locked ruff
          and the stale graph of every README folder above the changes is redrawn (``DerivedFiles.refresh``), so the
          commit holds what CI's ``ruff format --check`` and README test want. ``git commit-tree`` runs no git hook,
          so the pre-commit step cannot do it here. A clean tree is made when a lock is rebuilt, the importers map
          is written, a container lies above the changes, a changed Python file exists, or a README folder above the
          changes has a stale graph: the last is judged from the digests only, never by running graphify.
    """

    LOCK_FILES: ClassVar[Tuple[Tuple[str, Tuple[str, ...], Tuple[str, ...]], ...]] = (
        ("uv.lock", ("pyproject.toml",), ("uv", "lock")),
        (
            "pnpm-lock.yaml",
            ("package.json", "pnpm-workspace.yaml"),
            ("pnpm", "install", "--lockfile-only", "--prefer-offline"),
        ),
    )
    LOCK_TIMEOUT_S: ClassVar[int] = 600
    TAIL_LINES: ClassVar[int] = 12

    def __init__(
        self,
        notes: List[str],
        git: Optional[TicketGit] = None,
        trees: Optional[GitTrees] = None,
        clean_trees: Optional[CleanTrees] = None,
        derived: Optional[DerivedFiles] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the rebuild of the locks.

        Args:
            notes (List[str]): The notes for the person, shared with the other parts of the command.
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            trees (Optional[GitTrees]): Writes the trees. Defaults to new ones on ``git``.
            clean_trees (Optional[CleanTrees]): The verifier's clean trees. Defaults to new ones.
            derived (Optional[DerivedFiles]): The files that belong to no ticket. Defaults to new ones.
            logger (Optional[Logger]): Logger instance.
        """
        self.notes = notes
        self.git = git if git else TicketGit()
        self.trees = trees if trees else GitTrees(self.git)
        self.clean_trees = clean_trees if clean_trees else CleanTrees()
        self.derived = derived if derived else DerivedFiles()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _rebuild(self, tree: Path, lock: str, command: Tuple[str, ...]) -> bytes:
        """Rebuild one lock in a clean tree and return its content.

        Args:
            tree (Path): The clean tree.
            lock (str): The lock file.
            command (Tuple[str, ...]): The command that rebuilds it.

        Returns:
            bytes: The rebuilt lock.

        Raises:
            SETicketTreeError: When the command times out or fails: CI would refuse the lock too.
        """
        try:
            result = subprocess.run(
                list(command), cwd=tree, capture_output=True, text=True, timeout=self.LOCK_TIMEOUT_S, check=False
            )
        except subprocess.TimeoutExpired as error:
            self.logger.error("%s timed out.", " ".join(command))
            raise SETicketTreeError(f"{' '.join(command)} timed out after {self.LOCK_TIMEOUT_S} s.") from error
        if result.returncode != 0:
            self.logger.error("%s exited with %d.", " ".join(command), result.returncode)
            tail = "\n".join((result.stdout + result.stderr).strip().splitlines()[-self.TAIL_LINES :])
            raise SETicketTreeError(
                f"{lock} could not be rebuilt from the ticket's own files with {' '.join(command)}. "  # noqa: E501
                f"Fix the ticket's manifests first:\n{tail}"
            )
        self.logger.info("Rebuilt %s from the ticket's own files.", lock)
        return (tree / lock).read_bytes()

    ############################
    # Publicly Exposed Methods #
    ############################

    def derives(self, home: Path, own: List[str]) -> bool:
        """Tell whether the ticket's own changes call for writing files again in a clean tree.

        Args:
            home (Path): The ticket's home.
            own (List[str]): The files the ticket changes.

        Returns:
            bool: True when a changed Python file exists, the importers map is written, a container lies above the
            changes or a README folder above them has a stale graph.
        """
        self.logger.debug("Derives: home %s, %d own.", home, len(own))
        if self.derived.formatter.python_files(home, own) or self.derived.writes_importers(own, home):
            return True
        return bool(self.derived.stale_containers(own, home)) or bool(self.derived.stale_graphs(own, home))

    def locks_to_rebuild(self, home: Path, own: List[str]) -> List[Tuple[str, Tuple[str, ...]]]:
        """Return the lock files the ticket's own changes call for rebuilding, each with its command.

        Args:
            home (Path): The ticket's home.
            own (List[str]): The files the ticket changes.

        Returns:
            List[Tuple[str, Tuple[str, ...]]]: Each lock and its command.

        Notes:
            A lock is rebuilt when the ticket changed a file it is computed from (a ``pyproject.toml``, a
            ``package.json``) or the lock itself, and the repository has that lock.
        """
        self.logger.debug("Locks to rebuild: home %s, %d own.", home, len(own))
        found = []
        for lock, sources, command in self.LOCK_FILES:
            calls = any(Path(name).name in sources or name == lock for name in own)
            exists = (home / lock).is_file() or bool(self.git.command(home, "ls-tree", "HEAD", "--", lock)[1])
            if calls and exists:
                found.append((lock, command))
        return found

    def rebuilt_locks(self, home: Path, paths: List[str]) -> Tuple[Dict[str, bytes], List[str]]:
        """Rebuild the lock files from the ticket's own tree: ``HEAD`` and the ticket's own files only.

        Args:
            home (Path): The ticket's home.
            paths (List[str]): The ticket's own files.

        Returns:
            Tuple[Dict[str, bytes], List[str]]: The content of each rebuilt lock and derived file, and a note for each
            one left as it is because its tool is missing or no clean tree can be made.

        Raises:
            SETicketTreeError: When a lock cannot be rebuilt from the ticket's own files: CI would refuse it too.
        """
        self.logger.debug("Rebuilt locks: home %s, %d paths.", home, len(paths))
        changed = self.git.command(
            home, "diff", "--no-renames", "--name-only", "HEAD", self.trees.snapshot(home), "--", *paths
        )[1]
        own = [name for name in changed.splitlines() if name]
        wanted = self.locks_to_rebuild(home, own)
        notes = [
            f"{lock} is not rebuilt: {command[0]} is not installed."
            for lock, command in wanted
            if not shutil.which(command[0])
        ]
        wanted = [(lock, command) for lock, command in wanted if shutil.which(command[0])]
        derived = self.derives(home, own)
        checks = self.clean_trees if wanted or derived else None
        if checks is None:
            return {}, notes + [f"{lock} is not rebuilt: no clean tree can be made." for lock, _ in wanted]
        tree = Path(checks.isolated_tree(own, home))
        rebuilt: Dict[str, bytes] = {}
        try:
            for lock, command in wanted:
                rebuilt[lock] = self._rebuild(tree, lock, command)
            if derived:
                written, left = self.derived.refresh(tree, own)
                notes += left
                rebuilt.update({name: (tree / name).read_bytes() for name in written})
        finally:
            checks.remove_tree(tree, home)
        return rebuilt, notes

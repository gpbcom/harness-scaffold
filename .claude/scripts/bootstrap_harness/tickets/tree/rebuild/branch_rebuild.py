from __future__ import annotations

# Standard library imports
import fcntl
import shutil
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.tree.finish.lock_rebuilder import LockRebuilder
from bootstrap_harness.tickets.tree.git.git_trees import GitTrees
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates
from bootstrap_harness.tickets.tree.work.shared_branch import SharedBranch


class BranchRebuild:
    """The shared branch's own commits, replayed on ``origin/develop`` so that a ticket's commit sits on it (TKT-5).

    Attributes:
        FINISH_LOCK (str): The lock, in the state folder, that lets one finish or refresh run at a time.
        REBUILD_PREFIX (str): The prefix of the temporary worktree's folder, beside the main checkout.
        notes (List[str]): The notes for the person, shared with the command.
        git (TicketGit): Runs git.
        trees (GitTrees): Writes the trees.
        states (TicketStates): Reads and writes the tickets' states.
        homes (TicketHomes): Finds the tickets' homes.
        shared (SharedBranch): Moves the main checkout to the rebuilt head.
        locks (LockRebuilder): Rebuilds the lock and derived files of a replayed commit.
        logger (Logger): Logger instance.

    Notes:
        - Each own commit is replayed in a temporary worktree detached at ``origin/develop``, with its message and
          author. A generated file (a lock file, a derived file) that conflicts takes the new base's version and is
          regenerated; any other conflict refuses, and nothing is changed.
        - The main checkout then moves to the new head with ``SharedBranch.move_to``, which keeps the running tickets'
          uncommitted work.
        - **The temporary worktree is always removed**, failure included (TKT-27).
    """

    FINISH_LOCK: ClassVar[str] = "finish.lock"
    REBUILD_PREFIX: ClassVar[str] = "rebuild-"

    def __init__(
        self,
        notes: List[str],
        git: Optional[TicketGit] = None,
        trees: Optional[GitTrees] = None,
        states: Optional[TicketStates] = None,
        homes: Optional[TicketHomes] = None,
        shared: Optional[SharedBranch] = None,
        locks: Optional[LockRebuilder] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the rebuild.

        Args:
            notes (List[str]): The notes for the person, shared with the command.
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            trees (Optional[GitTrees]): Writes the trees. Defaults to new ones on ``git``.
            states (Optional[TicketStates]): The states. Defaults to new ones on ``git``.
            homes (Optional[TicketHomes]): The homes. Defaults to new ones on ``git``.
            shared (Optional[SharedBranch]): The shared branch. Defaults to a new one.
            locks (Optional[LockRebuilder]): Rebuilds the locks. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.notes = notes
        self.git = git if git else TicketGit()
        self.trees = trees if trees else GitTrees(self.git)
        self.states = states if states else TicketStates(self.git)
        self.homes = homes if homes else TicketHomes(self.git)
        self.shared = shared if shared else SharedBranch(self.git, self.trees, self.states, self.homes)
        self.locks = locks if locks else LockRebuilder(notes, git=self.git, trees=self.trees)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_generated(self, name: str, containers: List[str]) -> bool:
        """Tell whether a file is generated, so that the new base's version wins a conflict.

        Args:
            name (str): The file, relative to the repository.
            containers (List[str]): The container folders of the tree.

        Returns:
            bool: ``True`` for a lock file or a derived file.
        """
        locks = [lock for lock, _, _ in self.locks.LOCK_FILES]
        generated = name in locks or self.shared.mergeable.is_generated(name)
        return generated or self.shared.derived.is_derived(name, containers)

    def _merge_list(self, worktree: Path, name: str) -> bool:
        """Resolve a conflicting file both sides only added lines to, and stage it.

        Args:
            worktree (Path): The temporary worktree.
            name (str): The file, relative to the repository.

        Returns:
            bool: True when it merged, False when a person must merge it.
        """
        stages = [self.trees.blob(worktree, "", f"{stage}:{name}") for stage in (1, 2, 3)]
        merged = self.shared.mergeable.merge(name, stages[0], stages[2], stages[1])
        if merged is None:
            self.logger.debug("%s does not merge by itself.", name)
            return False
        (worktree / name).write_bytes(merged)
        self.git.command(worktree, "add", "--", name)
        return True

    def _take_base(self, worktree: Path, name: str) -> None:
        """Resolve a conflicting generated file with the new base's version.

        Args:
            worktree (Path): The temporary worktree.
            name (str): The file, relative to the repository.
        """
        if self.git.command(worktree, "cat-file", "-e", f"HEAD:{name}", check=False)[0] == 0:
            self.git.command(worktree, "checkout", "HEAD", "--", name)
        else:
            self.git.command(worktree, "rm", "-q", "-f", "--cached", "--", name)
            (worktree / name).unlink(missing_ok=True)
        self.logger.debug("Took the new base's version of %s.", name)

    def _replay(self, worktree: Path, commit: str, containers: List[str]) -> Optional[str]:
        """Replay one commit in the worktree, with its message and author.

        Args:
            worktree (Path): The temporary worktree, at the commit to replay onto.
            commit (str): The commit to replay.
            containers (List[str]): The container folders of the tree.

        Returns:
            Optional[str]: The new commit, or ``None`` when the base already holds its changes.

        Raises:
            SETicketTreeError: When the commit conflicts on a file that is not generated.
        """
        subject = self.git.command(worktree, "log", "-1", "--format=%s", commit)[1]
        paths = self.git.command(worktree, "diff-tree", "--no-commit-id", "--no-renames", "-r", "--name-only", commit)[
            1
        ]
        if self.git.command(worktree, "cherry-pick", "--no-commit", commit, check=False)[0] != 0:
            unmerged = self.git.command(worktree, "diff", "--name-only", "--diff-filter=U")[1].splitlines()
            lists = [name for name in unmerged if not self._is_generated(name, containers)]
            others = [name for name in lists if not self._merge_list(worktree, name)]
            if others or not unmerged:
                self.logger.error("Refused the rebuild: %s conflicts.", commit)
                raise SETicketTreeError(
                    f"Replaying {subject!r} on {self.git.REMOTE}/{self.git.DEVELOP} conflicts on these files: "
                    f"{', '.join(others or ['unknown'])}. "  # noqa: E501
                    f"Merge them by hand, then run again. "
                    f"Nothing was changed."
                )
            for name in set(unmerged) - set(lists):
                self._take_base(worktree, name)
        rebuilt, notes = self.locks.rebuilt_locks(worktree, [name for name in paths.splitlines() if name])
        self.notes.extend(f"note: {note}" for note in notes)
        for name, content in rebuilt.items():
            (worktree / name).parent.mkdir(parents=True, exist_ok=True)
            (worktree / name).write_bytes(content)
            self.git.command(worktree, "add", "--", name)
        if self.git.command(worktree, "diff", "--cached", "--quiet", check=False)[0] == 0:
            self.logger.info("Dropped %s: the new base already holds its changes.", commit)
            return None
        who = self.git.command(worktree, "log", "-1", "--format=%cn%n%ce", commit)[1].splitlines()
        self.git.command(
            worktree,
            *("-c", f"user.name={who[0]}", "-c", f"user.email={who[1]}"),
            *("commit", "--quiet", "--no-verify", "-C", commit),
        )
        return self.git.head(worktree)

    def _remove(self, home: Path, worktree: Path) -> None:
        """Remove the temporary worktree, whatever state it is in.

        Args:
            home (Path): The main checkout.
            worktree (Path): The temporary worktree.
        """
        self.git.command(home, "worktree", "remove", "--force", str(worktree), check=False)
        shutil.rmtree(worktree, ignore_errors=True)
        self.git.command(home, "worktree", "prune", check=False)
        self.logger.debug("Removed the temporary worktree %s.", worktree)

    ############################
    # Publicly Exposed Methods #
    ############################

    def behind(self, home: Path) -> bool:
        """Tell whether the shared branch lacks commits of ``origin/develop``.

        Args:
            home (Path): The main checkout.

        Returns:
            bool: ``True`` when the branch is the shared one, has a remote, and ``origin/develop`` is not an ancestor
            of its head. It never raises.
        """
        try:
            if not self.homes.follows_develop(home) or not self.git.has_remote(home):
                return False
            target = self.shared.shared_start(home)
            if target != f"{self.git.REMOTE}/{self.git.DEVELOP}":
                return False
            behind = self.git.command(home, "merge-base", "--is-ancestor", target, "HEAD", check=False)[0] != 0
        except SETicketTreeError as error:
            self.logger.warning("Could not tell whether the branch is behind: %s", error)
            return False
        self.logger.debug("Behind: %s.", behind)
        return behind

    def own_commits(self, home: Path, onto: str) -> List[str]:
        """Return the commits of ``HEAD`` that ``onto`` lacks, oldest first.

        Args:
            home (Path): The main checkout.
            onto (str): The commit they are replayed onto.

        Returns:
            List[str]: The commits.
        """
        listing = self.git.command(home, "rev-list", "--reverse", "--topo-order", f"{onto}..HEAD")[1]
        return [line for line in listing.splitlines() if line]

    def rebuild(self, top: Path, resolved: Optional[List[str]] = None) -> JsonTypes.Object:
        """Replay the shared branch's own commits on ``origin/develop`` and move the main checkout there.

        Args:
            top (Path): A checkout of the repository.
            resolved (Optional[List[str]]): The files already merged by hand, as ``SharedBranch.move_to`` takes them.

        Returns:
            JsonTypes.Object: The result of ``move_to``, with ``onto``, ``rebuilt`` (old, new, subject of each commit)
            and ``dropped``. Nothing moves when the branch is not behind.

        Raises:
            SETicketTreeError: When the main checkout is not on the shared branch, when a commit conflicts on a file
                that is not generated, when a merge commit is among the own commits, when a lock cannot be rebuilt, or
                when the running tickets' work conflicts. Nothing is changed.
        """
        home = self.homes.checkout_of(top)
        shared = self.homes.SHARED_BRANCH
        if not self.homes.follows_develop(home):
            self.logger.error("Refused the rebuild: the main checkout is not on %s.", shared)
            raise SETicketTreeError(f"The main checkout is not on {shared}: there is no shared branch to rebuild.")
        if not self.behind(home):
            code, onto = self.git.command(
                home, "rev-parse", "--verify", "--quiet", f"{self.git.REMOTE}/{self.git.DEVELOP}", check=False
            )
            return {
                "moved": False,
                "head": self.git.head(home),
                "onto": onto if code == 0 else "",
                "rebuilt": [],
                "dropped": [],
            }
        onto = self.git.command(home, "rev-parse", f"{self.git.REMOTE}/{self.git.DEVELOP}")[1]
        merges = self.git.command(home, "rev-list", "--merges", f"{onto}..HEAD")[1].split()
        if merges:
            self.logger.error("Refused the rebuild: %d merge commits.", len(merges))
            raise SETicketTreeError(
                f"The branch holds merge commits: {', '.join(merges)}. "  # noqa: E501
                f"Only plain commits are replayed. "
                f"Nothing was changed."
            )
        commits = self.own_commits(home, onto)
        worktree = Path(tempfile.mkdtemp(prefix=f"{home.name}-{self.REBUILD_PREFIX}", dir=home.parent))
        rebuilt: List[Dict[str, str]] = []
        dropped: List[str] = []
        try:
            self.git.command(home, "worktree", "add", "--quiet", "--detach", "--force", str(worktree), onto)
            containers = self.shared.derived.container_folders(worktree)
            for commit in commits:
                subject = self.git.command(home, "log", "-1", "--format=%s", commit)[1]
                new = self._replay(worktree, commit, containers)
                if new is None:
                    dropped.append(commit)
                else:
                    rebuilt.append({"old": commit, "new": new, "subject": subject})
            target = self.git.head(worktree)
            result = self.shared.move_to(home, target, resolved)
        finally:
            self._remove(home, worktree)
        result["onto"] = onto
        result["rebuilt"] = list(rebuilt)
        result["dropped"] = list(dropped)
        self.logger.info("Rebuilt %d commits on %s, dropped %d.", len(rebuilt), onto, len(dropped))
        return result

    def refresh(self, top: Path, resolved: Optional[List[str]] = None) -> JsonTypes.Object:
        """Rebuild the shared branch on ``origin/develop`` under the finish lock, and push nothing.

        Args:
            top (Path): A checkout of the repository.
            resolved (Optional[List[str]]): The files already merged by hand.

        Returns:
            JsonTypes.Object: The result of ``rebuild``.
        """
        home = self.homes.checkout_of(top)
        lock_path = self.git.common_dir(home) / self.states.STATE_FOLDER / self.FINISH_LOCK
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        with lock_path.open("w", encoding="utf-8") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            return self.rebuild(top, resolved)

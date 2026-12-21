from __future__ import annotations

# Standard library imports
import shutil
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.models.exceptions import SECleanTreeError
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.tree.finish.lock_rebuilder import LockRebuilder
from bootstrap_harness.tickets.tree.finish.ticket_publisher import TicketPublisher
from bootstrap_harness.tickets.tree.git.git_trees import GitTrees
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.lock.home_lock import HomeLock
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates
from bootstrap_harness.tickets.tree.work.shared_branch import SharedBranch


class BranchRebuild:
    """The shared branch's own commits, replayed on ``origin/develop`` so that a ticket's commit sits on it (TKT-5).

    Attributes:
        LANDING_ATTEMPTS (int): How many times ``land`` rebuilds the branch on ``origin/develop`` when ``develop``
            keeps moving while it is rebuilt.
        REBUILD_PREFIX (str): The prefix of the temporary worktree's folder, beside the main checkout.
        notes (List[str]): The notes for the person, shared with the command.
        git (TicketGit): Runs git.
        trees (GitTrees): Writes the trees.
        states (TicketStates): Reads and writes the tickets' states.
        homes (TicketHomes): Finds the tickets' homes.
        shared (SharedBranch): Moves the main checkout to the rebuilt head.
        locks (LockRebuilder): Rebuilds the lock and derived files of a replayed commit.
        publisher (TicketPublisher): Pushes a rebuilt branch whose pull request is open, with ``refresh --push``.
        lock (HomeLock): The lock of the home ``refresh`` runs in.
        logger (Logger): Logger instance.

    Notes:
        - Each own commit is replayed in a temporary worktree detached at ``origin/develop``, with its message and
          author. A generated file (a lock file, a derived file) that conflicts takes the new base's version and is
          regenerated; any other conflict refuses, and nothing is changed.
        - **A file the person merged by hand is named ``merged``** (``refresh --merged <file>``, L-114): its working
          copy in the checkout, read before anything changes, is staged for that path in each replayed commit that
          conflicts on it, instead of refusing. It is refused, and nothing is changed, when it is missing or still
          holds a conflict marker. A conflict on a file not named still refuses, and its message says how to merge it
          and what to run: the same commit replayed onto the same base would otherwise conflict forever, and the
          branch may hold no merge commit.
        - The main checkout then moves to the new head with ``SharedBranch.move_to``, which keeps the running tickets'
          uncommitted work. With ``mark_readmes`` (``finish --mark-readmes``, L-139), READMEs of that work that are the
          only conflicts with the new head get their merge with conflict markers and nothing moves, as at the gate
          (L-126); a run named ``resolved`` then keeps their working copies.
        - **The temporary worktree is always removed**, failure included (TKT-27).
        - ``refresh`` pushes nothing, unless it is given the ticket to push for (``refresh --push``): the branch must be
          the shared one or the ticket's own, published, with an open pull request, which is checked before anything
          changes. The rebuilt branch is then pushed with a lease on its published head (``TicketPublisher.republish``).
        - **``refresh`` holds the lock of its home only** (``HomeLock``): ``finish.lock`` in the main checkout, which
          every running ticket shares, and a lock of its own in a ticket's own home, which never waits for the
          finishes of other homes. T3.10's refresh of #421 waited more than 40 minutes behind three of them.
        - **``origin/develop`` is fetched once the home's lock is held** (``behind`` through
          ``SharedBranch.shared_start``), and fetched again after each rebuild (``land``, L-121, L-128): a rebuild
          draws locks and graphs for many minutes, and ``develop`` may move meanwhile. T3.26's refresh fetched
          ``33445427`` at 12:23, #403 merged at 12:26, and it pushed at 12:38 a commit on the old ``develop``, so its
          pull request #402 still conflicted.
        - **The graphs are drawn before ``finish.lock`` is taken** (``predraw``, L-142): a run in the main checkout
          first replays the branch on ``origin/develop`` in a temporary worktree of its own, and ``finish`` its
          ticket's commit on top of it, drawing every graph they make stale into the drawer's ``drawn``; under the
          lock the same rebuild writes each graph from there, and draws only one whose sources changed meanwhile. A
          graph takes about a minute: T3.10's refresh held ``finish.lock`` more than 100 minutes drawing its graphs,
          while the finish of T7.04 waited. ``predraw`` changes nothing the run commits or pushes, and a
          refusal there is left to the locked run, which raises it. A run in a ticket's own home holds its own lock
          only, so it draws under it.
    """

    REBUILD_PREFIX: ClassVar[str] = "rebuild-"
    LANDING_ATTEMPTS: ClassVar[int] = 3

    def __init__(
        self,
        notes: List[str],
        git: Optional[TicketGit] = None,
        trees: Optional[GitTrees] = None,
        states: Optional[TicketStates] = None,
        homes: Optional[TicketHomes] = None,
        shared: Optional[SharedBranch] = None,
        locks: Optional[LockRebuilder] = None,
        publisher: Optional[TicketPublisher] = None,
        lock: Optional[HomeLock] = None,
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
            publisher (Optional[TicketPublisher]): Pushes the rebuilt branch. Defaults to a new one on ``git``.
            lock (Optional[HomeLock]): The lock of the home. Defaults to a new one on ``git`` and ``homes``.
            logger (Optional[Logger]): Logger instance.
        """
        self.notes = notes
        self.git = git if git else TicketGit()
        self.trees = trees if trees else GitTrees(self.git)
        self.states = states if states else TicketStates(self.git)
        self.homes = homes if homes else TicketHomes(self.git)
        self.shared = shared if shared else SharedBranch(self.git, self.trees, self.states, self.homes)
        self.locks = locks if locks else LockRebuilder(notes, git=self.git, trees=self.trees)
        self.publisher = publisher if publisher else TicketPublisher(notes, self.git)
        self.lock = lock if lock else HomeLock(self.git, self.homes)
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

    def _hand_merged(self, home: Path, merged: List[str]) -> Dict[str, bytes]:
        """Read the files the person merged by hand, from the checkout's working copy.

        Args:
            home (Path): The checkout whose branch is rebuilt.
            merged (List[str]): The files, relative to the checkout, named ``merged``.

        Returns:
            Dict[str, bytes]: Each file's merged content.

        Raises:
            SETicketTreeError: When a file named is missing or still holds a conflict marker. Nothing is changed.
        """
        contents: Dict[str, bytes] = {}
        for name in merged:
            path = home / name
            if not path.is_file():
                self.logger.error("Refused the rebuild: %s is named merged but is not in %s.", name, home)
                raise SETicketTreeError(
                    f"{name} is named merged but {home} holds no such file. "  # noqa: E501
                    f"Write it there as it must read on top of {self.git.REMOTE}/{self.git.DEVELOP}, then run again. "
                    f"Nothing was changed."
                )
            content = path.read_bytes()
            if any(marker in content for marker in self.shared.CONFLICT_MARKERS):
                self.logger.error("Refused the rebuild: %s still holds conflict markers.", name)
                raise SETicketTreeError(
                    f"{name} is named merged but still holds a conflict marker. "  # noqa: E501
                    f"Finish its merge in {home}, then run again. "
                    f"Nothing was changed."
                )
            contents[name] = content
        self.logger.debug("Read %d files merged by hand.", len(contents))
        return contents

    def _take_merged(self, worktree: Path, name: str, content: bytes) -> None:
        """Resolve a conflicting file with the content the person merged by hand, and stage it.

        Args:
            worktree (Path): The temporary worktree.
            name (str): The file, relative to the repository.
            content (bytes): Its merged content.
        """
        (worktree / name).write_bytes(content)
        self.git.command(worktree, "add", "--", name)
        self.logger.debug("Took the hand-merged version of %s.", name)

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

    def _replay(
        self, home: Path, worktree: Path, commit: str, containers: List[str], merged: Dict[str, bytes]
    ) -> Optional[str]:
        """Replay one commit in the worktree, with its message and author.

        Args:
            home (Path): The checkout whose branch is rebuilt, named in the refusal.
            worktree (Path): The temporary worktree, at the commit to replay onto.
            commit (str): The commit to replay.
            containers (List[str]): The container folders of the tree.
            merged (Dict[str, bytes]): The files merged by hand, with their content.

        Returns:
            Optional[str]: The new commit, or ``None`` when the base already holds its changes.

        Raises:
            SETicketTreeError: When the commit conflicts on a file that is not generated, does not merge by itself
                and is not merged by hand, or when the replay fails with no conflicting file.
        """
        subject = self.git.command(worktree, "log", "-1", "--format=%s", commit)[1]
        paths = self.git.command(worktree, "diff-tree", "--no-commit-id", "--no-renames", "-r", "--name-only", commit)[
            1
        ]
        if self.git.command(worktree, "cherry-pick", "--no-commit", commit, check=False)[0] != 0:
            unmerged = self.git.command(worktree, "diff", "--name-only", "--diff-filter=U")[1].splitlines()
            onto = f"{self.git.REMOTE}/{self.git.DEVELOP}"
            if not unmerged:
                self.logger.error("Refused the rebuild: %s failed with no conflicting file.", commit)
                raise SETicketTreeError(
                    f"Replaying {subject!r} on {onto} failed with no conflicting file. "  # noqa: E501
                    f"Nothing was changed."
                )
            lists = [name for name in unmerged if not self._is_generated(name, containers)]
            by_hand = [name for name in lists if name in merged]
            others = [name for name in lists if name not in merged and not self._merge_list(worktree, name)]
            if others:
                named = " ".join(f"--merged {name}" for name in sorted(by_hand + others))
                self.logger.error("Refused the rebuild: %s conflicts on %d files.", commit, len(others))
                raise SETicketTreeError(
                    f"Replaying {subject!r} on {onto} conflicts on these files: {', '.join(others)}. "  # noqa: E501
                    f"Merge each one by hand in {home}, as it must read on top of {onto}, with no conflict marker. "
                    f"Its two sides are git show {onto}:<file> and git show {commit[:12]}:<file>. "
                    f"Then run the same refresh again with {named}. "
                    f"Nothing was changed."
                )
            for name in by_hand:
                self._take_merged(worktree, name, merged[name])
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

    def _refuse_merges(self, home: Path, onto: str) -> None:
        """Refuse a branch whose own commits hold a merge commit, which a rebuild never replays.

        Args:
            home (Path): The checkout whose branch is rebuilt.
            onto (str): The commit the own commits are replayed onto.

        Raises:
            SETicketTreeError: When a merge commit is among the own commits. Nothing is changed.
        """
        merges = self.git.command(home, "rev-list", "--merges", f"{onto}..HEAD")[1].split()
        if merges:
            self.logger.error("Refused the rebuild: %d merge commits.", len(merges))
            raise SETicketTreeError(
                f"The branch holds merge commits: {', '.join(merges)}. "  # noqa: E501
                f"Only plain commits are replayed. "
                f"Nothing was changed."
            )

    def _replay_all(
        self, home: Path, worktree: Path, onto: str, commits: List[str], merged: Dict[str, bytes]
    ) -> Tuple[List[Dict[str, str]], List[str]]:
        """Make the temporary worktree at ``onto`` and replay the own commits there, oldest first.

        Args:
            home (Path): The checkout whose branch is rebuilt.
            worktree (Path): The temporary worktree's folder, which the caller removes.
            onto (str): The commit the own commits are replayed onto.
            commits (List[str]): The own commits, oldest first.
            merged (Dict[str, bytes]): The files merged by hand, with their content.

        Returns:
            Tuple[List[Dict[str, str]], List[str]]: Each commit replayed (old, new, subject), and the commits dropped
            because the base already holds their changes.

        Raises:
            SETicketTreeError: When git cannot make the worktree, or ``_replay`` refuses a commit.
        """
        self.git.command(home, "worktree", "add", "--quiet", "--detach", "--force", str(worktree), onto)
        containers = self.shared.derived.container_folders(worktree)
        rebuilt: List[Dict[str, str]] = []
        dropped: List[str] = []
        for commit in commits:
            subject = self.git.command(home, "log", "-1", "--format=%s", commit)[1]
            new = self._replay(home, worktree, commit, containers, merged)
            if new is None:
                dropped.append(commit)
            else:
                rebuilt.append({"old": commit, "new": new, "subject": subject})
        self.logger.debug("Replayed %d commits on %s, dropped %d.", len(rebuilt), onto, len(dropped))
        return rebuilt, dropped

    def _overlay(self, home: Path, worktree: Path, own: List[str]) -> None:
        """Copy the ticket's own changes of the checkout's working copy into the temporary worktree.

        Args:
            home (Path): The checkout that holds the ticket's uncommitted work.
            worktree (Path): The temporary worktree, at the rebuilt head.
            own (List[str]): The ticket's own files and folders.

        Notes:
            - A file the ticket changed is copied, and one it deleted is deleted, as ``finish`` will find them on top
              of the rebuilt head once ``SharedBranch.move_to`` moved the checkout there.
        """
        changed = self.git.command(
            home, "diff", "--no-renames", "--name-only", "HEAD", self.trees.snapshot(home), "--", *own
        )[1]
        names = [name for name in changed.splitlines() if name]
        for name in names:
            source, target = home / name, worktree / name
            if source.is_file():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
            else:
                target.unlink(missing_ok=True)
        self.logger.debug("Laid %d own changes of %s on the rebuilt head.", len(names), home)

    def _predraw_once(self, home: Path, merged: Optional[List[str]], own: List[str], behind: bool) -> None:
        """Rebuild once, in temporary trees, what the locked run commits, and throw it away but the graphs drawn.

        Args:
            home (Path): The main checkout.
            merged (Optional[List[str]]): The files merged by hand that a replayed commit conflicts on.
            own (List[str]): The ticket's own files and folders, none for a ``refresh``.
            behind (bool): Whether the branch lacks commits of ``origin/develop``, so it is replayed on it first.

        Raises:
            SETicketTreeError: When a merge commit is among the own commits, a file named merged is refused, a commit
                does not replay, or a lock cannot be rebuilt. The locked run raises the same refusal.
            SECleanTreeError: When git cannot make the clean tree.
        """
        if not behind:
            if own:
                self.locks.rebuilt_locks(home, own)
            self.logger.debug("Drew the graphs of the commit of %s on its own head.", home)
            return
        onto = self.git.command(home, "rev-parse", f"{self.git.REMOTE}/{self.git.DEVELOP}")[1]
        self._refuse_merges(home, onto)
        commits = self.own_commits(home, onto)
        contents = self._hand_merged(home, merged or [])
        worktree = Path(tempfile.mkdtemp(prefix=f"{home.name}-{self.REBUILD_PREFIX}", dir=home.parent))
        try:
            self._replay_all(home, worktree, onto, commits, contents)
            if own:
                self._overlay(home, worktree, own)
                self.locks.rebuilt_locks(worktree, own)
        finally:
            self._remove(home, worktree)
        self.logger.debug("Drew the graphs of %d commits of %s replayed on %s.", len(commits), home, onto)

    def _published(self, home: Path, ticket: str) -> str:
        """Return the published head of the branch ``refresh --push`` would push, refusing a branch it never pushes.

        Args:
            home (Path): The checkout whose branch is rebuilt.
            ticket (str): The ticket whose open pull request receives the rebuilt branch.

        Returns:
            str: The head the remote had for the branch when it was last fetched.

        Raises:
            SETicketTreeError: When the branch is neither the shared one nor the ticket's own, the checkout has no
                remote, the branch was never pushed, or no pull request of it is open. Nothing is changed.
        """
        branch = self.git.current_branch(home)
        accepted = (self.homes.SHARED_BRANCH, self.homes.ticket_branch(ticket))
        if branch not in accepted or not self.git.has_remote(home):
            self.logger.error("Refused refresh --push: %s is not %s or %s with a remote.", branch, *accepted)
            raise SETicketTreeError(
                f"refresh --push runs in the main checkout on {accepted[0]}, or in {ticket}'s own home on "  # noqa: E501
                f"{accepted[1]}, with its remote. "
                f"This checkout is on {branch or 'no branch'}. "
                f"Nothing was changed."
            )
        published = self.publisher.published_head(home, branch)
        if not published:
            self.logger.error("Refused refresh --push: %s was never pushed.", branch)
            raise SETicketTreeError(
                f"{branch} was never pushed: refresh --push only updates a published branch. "  # noqa: E501
                f"ticket_tree.py finish publishes a ticket the first time. "
                f"Nothing was changed."
            )
        if not self.publisher.open_pull_requests(home, branch):
            self.logger.error("Refused refresh --push: no pull request of %s is open.", branch)
            raise SETicketTreeError(
                f"No pull request of {branch} is open. "  # noqa: E501
                f"refresh --push only updates the open pull request that holds {ticket}. "
                f"Nothing was changed."
            )
        self.logger.debug("%s was published at %s.", branch, published)
        return published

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

    def rebuild(
        self,
        top: Path,
        resolved: Optional[List[str]] = None,
        merged: Optional[List[str]] = None,
        mark_readmes: bool = False,
    ) -> JsonTypes.Object:
        """Replay the shared branch's own commits on ``origin/develop`` and move the main checkout there.

        Args:
            top (Path): A checkout of the repository.
            resolved (Optional[List[str]]): The files already merged by hand, as ``SharedBranch.move_to`` takes them.
            merged (Optional[List[str]]): The files a replayed commit conflicts on that the person merged by hand in
                the checkout's working copy, staged instead of refusing.
            mark_readmes (bool): Whether READMEs of the running tickets' uncommitted work that are the only conflicts
                with the rebuilt head get their merge with conflict markers, as ``SharedBranch.move_to`` writes it,
                instead of a refusal (L-126).

        Returns:
            JsonTypes.Object: The result of ``move_to``, with ``onto``, ``rebuilt`` (old, new, subject of each commit)
            and ``dropped``. Nothing moves when the branch is not behind, nor when READMEs were written with their
            conflict markers: they are listed under ``readmes`` and the replayed commits are left with the temporary
            worktree.

        Raises:
            SETicketTreeError: When the main checkout is not on the shared branch, when a commit conflicts on a file
                that is not generated nor merged by hand, when a file named merged is missing or holds a conflict
                marker, when a merge commit is among the own commits, when a lock cannot be rebuilt, or when the
                running tickets' work conflicts. Nothing is changed.

        Notes:
            - ``behind`` fetches ``develop`` first, so ``origin/develop`` is read as the remote has it now; a fetch that
              fails leaves the one already fetched (TKT-24).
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
        self._refuse_merges(home, onto)
        commits = self.own_commits(home, onto)
        contents = self._hand_merged(home, merged or [])
        worktree = Path(tempfile.mkdtemp(prefix=f"{home.name}-{self.REBUILD_PREFIX}", dir=home.parent))
        try:
            rebuilt, dropped = self._replay_all(home, worktree, onto, commits, contents)
            target = self.git.head(worktree)
            result = self.shared.move_to(home, target, resolved, mark_readmes)
        finally:
            self._remove(home, worktree)
        result["onto"] = onto
        result["rebuilt"] = list(rebuilt)
        result["dropped"] = list(dropped)
        readmes = result.get(self.shared.READMES_KEY)
        if isinstance(readmes, list) and readmes:
            self.logger.warning("The branch stays: %d READMEs to merge with %s first.", len(readmes), onto)
            return result
        self.logger.info("Rebuilt %d commits on %s, dropped %d.", len(rebuilt), onto, len(dropped))
        return result

    def predraw(self, top: Path, merged: Optional[List[str]] = None, own: Optional[List[str]] = None) -> None:
        """Draw, before ``finish.lock`` is taken, the graphs a run in the main checkout would draw under it (L-142).

        Args:
            top (Path): A checkout of the repository.
            merged (Optional[List[str]]): The files merged by hand that a replayed commit conflicts on, as ``rebuild``
                takes them.
            own (Optional[List[str]]): The ticket's own files and folders, when ``finish`` commits them on top of the
                rebuilt head; none for a ``refresh``.

        Notes:
            - The branch is replayed on ``origin/develop`` in a temporary worktree of its own when it is behind, and
              the ticket's own changes are laid on the result, then the locks and graphs of that commit are rebuilt
              in a clean tree (``LockRebuilder.rebuilt_locks``), all of it thrown away: only the graphs drawn stay, in
              the drawer's ``drawn``, which the locked run writes from.
            - **When ``develop`` moved while they were drawn, they are drawn again on it**, at most
              ``LANDING_ATTEMPTS`` times, each time only the graphs whose sources changed: the locked run then finds
              them all drawn unless ``develop`` moves in the short time it waits for the lock.
            - **Nothing of the checkout, its branch nor the notes changes**, and the temporary worktree and clean tree
              are removed whatever happens (TKT-27).
            - A run in a ticket's own home draws nothing here: it holds its home's lock only, which no other home
              waits for.
            - A refusal (a conflict, a merge commit, a lock that cannot be rebuilt) is logged as a warning and left to
              the locked run, which raises it.
        """
        home = self.homes.checkout_of(top)
        if self.lock.is_own_home(home):
            self.logger.debug("%s holds its own lock: its graphs are drawn under it.", home)
            return
        count = len(self.notes)
        drawn: Optional[str] = None
        try:
            for _ in range(self.LANDING_ATTEMPTS):
                behind = self.behind(home)
                code, onto = self.git.command(
                    home, "rev-parse", "--verify", "--quiet", f"{self.git.REMOTE}/{self.git.DEVELOP}", check=False
                )
                onto = onto if code == 0 else ""
                if onto == drawn:
                    break
                self._predraw_once(home, merged, own or [], behind)
                drawn = onto
        except (SETicketTreeError, SECleanTreeError) as error:
            self.logger.warning(
                "The graphs of %s are drawn under its lock: drawing them first stopped (%s).", home, error
            )
        finally:
            del self.notes[count:]
        self.logger.info("Drew the graphs of %s before taking its lock, on %s.", home, drawn or "no develop")

    def land(
        self,
        top: Path,
        rerun: str,
        resolved: Optional[List[str]] = None,
        merged: Optional[List[str]] = None,
    ) -> Optional[JsonTypes.Object]:
        """Rebuild the branch on the current ``origin/develop`` as long as ``develop`` moved, before it is published.

        Args:
            top (Path): A checkout of the repository.
            rerun (str): The command that publishes the branch, named in a refusal.
            resolved (Optional[List[str]]): The files already merged by hand, as ``rebuild`` takes them.
            merged (Optional[List[str]]): The files merged by hand that a replayed commit conflicts on.

        Returns:
            Optional[JsonTypes.Object]: The last rebuild's result, or ``None`` when the branch already holds
            ``origin/develop`` or the repository has no remote.

        Raises:
            SETicketTreeError: When a commit of the branch conflicts with ``develop`` on a file that is not generated
                nor merged by hand, or ``develop`` moved at each of the ``LANDING_ATTEMPTS``. Nothing is published.

        Notes:
            - ``behind`` fetches ``develop`` first, so the branch is judged against the remote as it is now, not as it
              was when the lock was taken (L-121, L-128).
        """
        home = self.homes.checkout_of(top)
        if not self.git.has_remote(home):
            self.logger.debug("No remote: nothing to land on.")
            return None
        onto = f"{self.git.REMOTE}/{self.git.DEVELOP}"
        landed: Optional[JsonTypes.Object] = None
        for attempt in range(1, self.LANDING_ATTEMPTS + 1):
            if not self.behind(home):
                self.logger.debug("The branch holds %s: it lands on it.", onto)
                return landed
            self.logger.warning("%s moved during the rebuild: rebuilding on it, attempt %d.", onto, attempt)
            try:
                landed = self.rebuild(top, resolved, merged)
            except SETicketTreeError as error:
                self.logger.error("Refused the landing: %s moved and the branch does not land on it.", onto)
                raise SETicketTreeError(
                    f"{onto} moved during the rebuild, and the branch does not land on it: nothing was published. "  # noqa: E501
                    f"{error} "
                    f"Once they are merged, run {rerun} again: it publishes the commit."
                ) from error
            self.logger.info("Rebuilt the branch on %s.", landed.get("onto"))
        if not self.behind(home):
            return landed
        self.logger.error("Refused the landing: %s kept moving during %d rebuilds.", onto, self.LANDING_ATTEMPTS)
        raise SETicketTreeError(
            f"{onto} moved again at each of {self.LANDING_ATTEMPTS} rebuilds: nothing was published. "  # noqa: E501
            f"Run {rerun} again: it publishes the commit."
        )

    def refresh(
        self,
        top: Path,
        resolved: Optional[List[str]] = None,
        push_ticket: Optional[str] = None,
        merged: Optional[List[str]] = None,
    ) -> JsonTypes.Object:
        """Rebuild the branch on ``origin/develop`` under the lock of its home, and push it only when asked.

        Args:
            top (Path): A checkout of the repository.
            resolved (Optional[List[str]]): The files already merged by hand.
            push_ticket (Optional[str]): The ticket whose open pull request receives the rebuilt branch
                (``refresh --push``), or ``None`` to push nothing.
            merged (Optional[List[str]]): The files merged by hand that a replayed commit conflicts on
                (``refresh --merged``).

        Returns:
            JsonTypes.Object: The result of the last ``rebuild``, with ``develop_moved``, the ``origin/develop`` the
            first rebuild was on, when ``develop`` moved during it; with ``push``, the result of
            ``TicketPublisher.republish``, when a ticket is given, and its ``pull_request_error`` when the pull request
            step failed after the push.

        Raises:
            SETicketTreeError: When ``rebuild`` or ``land`` refuses, or, with a ticket, when ``_published`` or
                ``TicketPublisher.republish`` refuses. A refusal before the rebuild changes nothing.
        """
        home = self.homes.checkout_of(top)
        if push_ticket:
            self._published(home, push_ticket)
        self.predraw(top, merged)
        with self.lock.held(home):
            published = self._published(home, push_ticket) if push_ticket else ""
            result = self.rebuild(top, resolved, merged)
            rerun = f"ticket_tree.py refresh --ticket {push_ticket} --push" if push_ticket else "ticket_tree.py refresh"
            landed = self.land(top, rerun, resolved, merged)
            if landed is not None:
                landed["develop_moved"] = result.get("onto", "")
                result = landed
            if not push_ticket:
                return result
            pushed = self.publisher.republish(home, push_ticket, published)
        result["push"] = pushed
        if pushed.get(self.publisher.PULL_REQUEST_ERROR):
            result[self.publisher.PULL_REQUEST_ERROR] = pushed[self.publisher.PULL_REQUEST_ERROR]
        self.logger.info("Refreshed %s and pushed: %s.", push_ticket, pushed.get("pushed"))
        return result

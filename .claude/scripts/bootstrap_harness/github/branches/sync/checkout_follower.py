from __future__ import annotations

# Standard library imports
import fcntl
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Dict, List, Optional, Set, TextIO, Tuple

# First-party imports
from bootstrap_harness.docs.readme_sources import ReadmeSources
from bootstrap_harness.tickets.tree.finish.ticket_publisher import TicketPublisher
from bootstrap_harness.tickets.tree.lock.home_lock import HomeLock
from bootstrap_harness.tickets.tree.state.own_home import OwnHome
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates
from bootstrap_harness.tickets.tree.work.shared_branch import SharedBranch


class CheckoutFollower:
    """The fast-forward of ``feature/tickets`` in the main checkout to ``develop``, when it has no commit of its own.

    Attributes:
        LOCKS (Tuple[str, ...]): The locks, in the state folder, of the commands that move or commit the shared
            branch: ``prepare``, and ``finish``, ``refresh`` and ``fixup`` in the main checkout.
        FINISH_COMMAND (str): The command that lands the shared branch's commits on ``develop`` and publishes them.
        shared (SharedBranch): The shared branch, which records the tickets' new start once it moved.
        git (TicketGit): Runs git.
        logger (Logger): Logger instance.

    Notes:
        - The ticket workflows run every gate step from the main checkout, so a harness fix merged on ``develop``
          only takes effect once the main checkout's branch holds it. On 2026-12-18 ``check_plan_paths.py T5.22``
          still refused two paths that #385 had fixed on ``develop``: ``feature/tickets`` was 17 commits behind,
          with nothing of its own (TKT-25).
        - **It moves the branch only when** the main checkout is on ``feature/tickets``, its head is an ancestor of
          ``develop`` (no commit of its own), and no file changed between the head and ``develop`` is changed,
          staged, deleted or untracked in the checkout. Otherwise it says why and changes nothing.
        - **A graph is no overlap**: a file of a ``.graphify/`` folder that both changed keeps its working copy,
          since no ticket commits a graph: they are drawn when a phase ends (TKT-16, TKT-29). Its working copy is put
          aside, the branch moves, and it is written back exactly.
        - The move is ``git merge --ff-only``: git checks every path before it writes one, so a refusal changes
          nothing. It never makes a commit, never rewrites history and never touches ``develop`` or ``master``.
        - Once moved, every ticket that lives in the main checkout records its new start (``record_states``).
        - **A branch with commits of its own that no longer merges onto ``develop`` names its repair** (L-121): GitHub
          cannot merge its pull request, nor bring it up to date, so the line names the conflicting files and the
          command that rebuilds it on ``develop`` and pushes it again, ``ticket_tree.py finish --ticket <ID>`` for
          its last ticket. The sync never pushes and never rebuilds ``feature/tickets`` itself (TKT-25).
        - It waits for no ``prepare`` or ``finish``: while one runs, it leaves the branch for the next sync.
        - Run again, it does nothing (TKT-23): a branch at ``develop`` prints no line.
    """

    LOCKS: ClassVar[Tuple[str, ...]] = (OwnHome.PREPARE_LOCK, HomeLock.SHARED_LOCK)
    FINISH_COMMAND: ClassVar[str] = "python3 .claude/scripts/tickets/ticket_tree.py finish --ticket"

    def __init__(self, shared: Optional[SharedBranch] = None, logger: Optional[Logger] = None) -> None:
        """Create the follower.

        Args:
            shared (Optional[SharedBranch]): The shared branch. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.shared = shared if shared else SharedBranch()
        self.git = self.shared.git
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _names(self, main: Path, *args: str) -> List[str]:
        """Return the paths a git command lists, one per NUL-terminated entry.

        Args:
            main (Path): The main checkout.
            *args (str): The arguments of git, ``-z`` among them.

        Returns:
            List[str]: The paths.
        """
        output = self.git.command(main, *args)[1]
        names = [name for name in output.split("\0") if name]
        self.logger.debug("git %s listed %d paths.", args[0], len(names))
        return names

    def _upstream(self, main: Path, head: str, target: str) -> Dict[str, str]:
        """Return every path that differs between the head and ``develop``, with its status (``A``, ``M``, ``D``...).

        Args:
            main (Path): The main checkout.
            head (str): The head of the shared branch.
            target (str): The commit of ``develop``.

        Returns:
            Dict[str, str]: Each path with its status letter.
        """
        entries = self._names(main, "diff", "--no-renames", "--name-status", "-z", head, target)
        changed = {entries[index + 1]: entries[index][:1] for index in range(0, len(entries) - 1, 2)}
        self.logger.debug("%d paths differ between %s and %s.", len(changed), head, target)
        return changed

    def _local(self, main: Path) -> Set[str]:
        """Return the tracked paths the checkout changed, staged or deleted against its head.

        Args:
            main (Path): The main checkout.

        Returns:
            Set[str]: The paths.
        """
        changed = set(self._names(main, "diff", "--no-renames", "--name-only", "-z", "HEAD"))
        changed.update(self._names(main, "diff", "--cached", "--no-renames", "--name-only", "-z", "HEAD"))
        self.logger.debug("%d tracked paths are changed in %s.", len(changed), main)
        return changed

    def _overlaps(self, main: Path, upstream: Dict[str, str]) -> List[str]:
        """Return the paths ``develop`` changed that the checkout holds changed, or untracked, ignored ones included.

        Args:
            main (Path): The main checkout.
            upstream (Dict[str, str]): The paths ``develop`` changed, with their status.

        Returns:
            List[str]: The overlapping paths, sorted.
        """
        local = self._local(main)
        found = sorted(
            name
            for name, status in upstream.items()
            if name in local or (status == "A" and ((main / name).exists() or (main / name).is_symlink()))
        )
        self.logger.debug("%d paths changed both in %s and upstream.", len(found), main)
        return found

    def _is_graph(self, name: str) -> bool:
        """Tell whether a path is a file of a graph folder, drawn from the code when a phase ends.

        Args:
            name (str): The path, relative to the checkout.

        Returns:
            bool: ``True`` for a file of a ``.graphify/`` folder.
        """
        return ReadmeSources.GRAPH_FOLDER in PurePosixPath(name).parts

    def _conflicts(self, main: Path, head: str, target: str) -> List[str]:
        """Return the files the branch's merge into ``develop`` conflicts on, as GitHub would merge its pull request.

        Args:
            main (Path): The main checkout.
            head (str): The head of the shared branch.
            target (str): The commit of ``develop``.

        Returns:
            List[str]: The conflicting files, sorted, none when the merge is clean.
        """
        code, output = self.git.command(
            main, "merge-tree", "--write-tree", "--name-only", "--no-messages", target, head, check=False
        )
        if code == 0:
            self.logger.debug("%s merges cleanly into %s.", head, target)
            return []
        conflicts = sorted({line for line in output.splitlines()[1:] if line.strip()})
        self.logger.warning("%s conflicts with %s on %d files.", head, target, len(conflicts))
        return conflicts

    def _own_ticket(self, main: Path, head: str, target: str) -> str:
        """Return the last ticket whose commit the branch holds and ``develop`` lacks.

        Args:
            main (Path): The main checkout.
            head (str): The head of the shared branch.
            target (str): The commit of ``develop``.

        Returns:
            str: The ticket ID, or ``<ID>`` when no commit names one.
        """
        subjects = self.git.command(main, "log", "--no-merges", "--format=%s", f"{target}..{head}")[1].splitlines()
        tickets = [match.group(1) for match in map(TicketPublisher.TICKET_SUBJECT.match, subjects) if match]
        self.logger.debug("The branch holds the commits of %d tickets.", len(tickets))
        return tickets[0] if tickets else "<ID>"

    def _take_locks(self, main: Path) -> Optional[List[TextIO]]:
        """Take the locks of ``prepare`` and ``finish`` without waiting.

        Args:
            main (Path): The main checkout.

        Returns:
            Optional[List[TextIO]]: The open lock files, closed to release them, or None when one is held.
        """
        folder = self.git.common_dir(main) / TicketStates.STATE_FOLDER
        folder.mkdir(parents=True, exist_ok=True)
        handles: List[TextIO] = []
        for name in self.LOCKS:
            handle = (folder / name).open("a", encoding="utf-8")
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                handle.close()
                for held in handles:
                    held.close()
                self.logger.info("The lock %s is held: the shared branch is left for the next sync.", name)
                return None
            handles.append(handle)
        self.logger.debug("Took the locks %s.", ", ".join(self.LOCKS))
        return handles

    def _restore(self, main: Path, saved: Dict[str, Optional[bytes]]) -> None:
        """Write back the working copies put aside, or remove a file the checkout had deleted.

        Args:
            main (Path): The main checkout.
            saved (Dict[str, Optional[bytes]]): Each path with its working copy, None when the checkout had none.
        """
        for name, content in saved.items():
            path = main / name
            if content is None:
                path.unlink(missing_ok=True)
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        self.logger.debug("Wrote back %d working copies in %s.", len(saved), main)

    def _forward(self, main: Path, head: str, target: str, graphs: List[str]) -> bool:
        """Fast-forward the checkout's branch to ``target``, the working copies of ``graphs`` put aside and kept.

        Args:
            main (Path): The main checkout.
            head (str): The head of the shared branch.
            target (str): The commit of ``develop``.
            graphs (List[str]): The graph files both changed, whose working copies are kept.

        Returns:
            bool: ``True`` when the branch moved, ``False`` when git refused, with nothing changed.
        """
        saved: Dict[str, Optional[bytes]] = {}
        for name in graphs:
            path = main / name
            saved[name] = path.read_bytes() if path.is_file() else None
            code, _ = self.git.command(main, "cat-file", "-e", f"{head}:{name}", check=False)
            if code == 0:
                self.git.command(main, "checkout", "--quiet", head, "--", name)
            else:
                path.unlink(missing_ok=True)
        code, _ = self.git.command(main, "merge", "--quiet", "--ff-only", target, check=False)
        self._restore(main, saved)
        if code != 0:
            self.logger.warning("git merge --ff-only %s exited with %d in %s: nothing changed.", target, code, main)
            return False
        self.logger.info("Fast-forwarded the branch of %s from %s to %s.", main, head, target)
        return True

    ############################
    # Publicly Exposed Methods #
    ############################

    def follow(self, main: Path, ref: str, dry_run: bool) -> List[str]:
        """Fast-forward ``feature/tickets`` in the main checkout to ``ref`` when it may, or say why it is left.

        Args:
            main (Path): The main checkout.
            ref (str): The reference of ``develop``, ``origin/develop`` when there is a remote.
            dry_run (bool): Whether only to say what would be done.

        Returns:
            List[str]: The lines to print, none when the checkout is on another branch or already at ``ref``.
        """
        shared = TicketHomes.SHARED_BRANCH
        if self.git.current_branch(main) != shared:
            self.logger.debug("The main checkout is not on %s: nothing to follow.", shared)
            return []
        code, target = self.git.command(main, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}", check=False)
        head = self.git.head(main)
        if code != 0 or head == target:
            self.logger.debug("%s already follows %s.", shared, ref)
            return []
        if self.git.command(main, "merge-base", "--is-ancestor", head, target, check=False)[0] != 0:
            self.logger.info("%s holds commits %s lacks: left.", shared, ref)
            conflicts = self._conflicts(main, head, target)
            if conflicts:
                return [
                    f"  ⚠️  {shared} left: its commits conflict with {ref} on {', '.join(conflicts)}, so their pull "
                    f"request cannot merge: land them on {ref} with {self.FINISH_COMMAND} "
                    f"{self._own_ticket(main, head, target)}"
                ]
            return [f"  ⏸️  {shared} left: it holds commits {ref} does not have, let their pull request merge"]
        overlaps = self._overlaps(main, self._upstream(main, head, target))
        graphs = [name for name in overlaps if self._is_graph(name)]
        blocking = [name for name in overlaps if not self._is_graph(name)]
        if blocking:
            self.logger.warning("%s left behind %s: %d local paths changed upstream too.", shared, ref, len(blocking))
            return [
                f"  ⏸️  {shared} left behind {ref}: the main checkout holds uncommitted or untracked changes to "
                f"files {ref} changed too: {', '.join(blocking)}"
            ]
        count = self.git.command(main, "rev-list", "--count", f"{head}..{target}")[1]
        kept = [f"     working copy kept of the graphs {ref} redrew too: {', '.join(graphs)}"] if graphs else []
        if dry_run:
            return [f"  ⏩ would fast-forward {shared} to {ref} in the main checkout ({count} commits)", *kept]
        handles = self._take_locks(main)
        if handles is None:
            return [f"  ⏸️  {shared} left behind {ref}: a ticket is being prepared or finished, the next sync moves it"]
        try:
            moved = self._forward(main, head, target, graphs)
            if moved:
                self.shared.record_states(main, target)
        finally:
            for handle in handles:
                handle.close()
        if not moved:
            return [f"  ⚠️  {shared} left behind {ref}: git refused the fast-forward, nothing changed"]
        return [
            f"  ⏩ {shared} fast-forwarded to {ref} in the main checkout ({count} commits), uncommitted and untracked "
            f"files kept",
            *kept,
        ]

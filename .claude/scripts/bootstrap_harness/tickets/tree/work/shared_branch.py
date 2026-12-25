from __future__ import annotations

# Standard library imports
import os
import stat
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.layout.derived_files import DerivedFiles
from bootstrap_harness.layout.mergeable_files import MergeableFiles
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.tree.finish.lock_rebuilder import LockRebuilder
from bootstrap_harness.tickets.tree.git.added_lines import AddedLines
from bootstrap_harness.tickets.tree.git.git_trees import GitTrees
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates


class SharedBranch:
    """The branch ``feature/tickets`` that every running ticket shares in the main checkout (TKT-5, TKT-16).

    Attributes:
        git (TicketGit): Runs git.
        trees (GitTrees): Writes the trees and patches.
        states (TicketStates): Reads and writes the tickets' states.
        homes (TicketHomes): Finds the tickets' homes.
        derived (DerivedFiles): The files that belong to no ticket.
        mergeable (MergeableFiles): Merges the files two tickets may both change.
        added (AddedLines): Tells the lines ``develop`` added that a file named resolved drops.
        logger (Logger): Logger instance.
        CONFLICT_MARKERS (Tuple[bytes, ...]): The lines git writes in a file it could not merge.
        README (str): The name of a folder's README, the only file whose conflict an agent may merge.
        READMES_KEY (str): The key of the READMEs written with conflict markers, in the output.
        MARK_LABELS (Tuple[str, str, str]): The names the conflict markers of a README give the ticket's version, the
            base and ``develop``'s version.
        EXECUTABLE_MODE (str): The index mode of an executable file.
        MODES_CHUNK (int): The most files one ``git ls-files`` call is given.
        PERSON_KEY (str): The key of the uncommitted files of no running ticket kept by a move, in the output.
        PERSON_OVER_KEY (str): The key of the person's generated files kept instead of the target's version.

    Notes:
        - ``prepare`` puts the main checkout on the shared branch, from ``origin/develop`` when no other ticket runs,
          and records where the ticket starts. Run again, it keeps the ticket's state.
        - ``follow_develop`` moves the branch to ``origin/develop`` once ``develop`` holds every commit of it, so that
          a harness fix merged on ``develop`` reaches the running tickets. Their uncommitted work stays: a file only
          ``develop`` changed is updated, a file both changed gets a three-way merge, and nothing changes at all when
          one of them conflicts.
        - **Every path ``develop`` deleted or moved away is removed from the main checkout**, unless a running ticket
          changed it (then it conflicts), with the bytecode of a removed Python file and the folders left empty: the
          old paths of the files #942 moved, and the ``__pycache__`` folders of deleted sources, stayed behind and
          confused the hooks, the scanners and later runs.
        - **A lock file never conflicts** (``uv.lock``, ``pnpm-lock.yaml``): it is generated, so the target's version
          wins and ``LockRebuilder`` regenerates it later.
        - **A derived file never conflicts** (D576): ``importers.yaml`` and a README graph that ``develop`` changed
          take ``develop``'s version, since they belong to no ticket; the map is then written again from the checkout
          once the branch has moved (``derived``), and a graph is never drawn (TKT-29, L-144).
        - **A move never discards the person's uncommitted change** (L-179): a file no running ticket owns is the
          person's, such as a README graph they drew again by hand. A lock, derived or generated file of theirs that
          the target changed too keeps its working copy (``person_kept_over_develop``), instead of the target's
          version; any other file of theirs is merged as a ticket's, and one that conflicts is refused, named as
          theirs. Once moved, every uncommitted file of no running ticket that stays is listed (``person_kept``).
          The move once wrote ``develop``'s graph over the one the person had drawn, without a word.
        - **A file named ``resolved`` keeps its working copy** when it conflicts: the person or a fixer already
          merged ``develop``'s version into it, so the old base no longer tells the change apart. It is refused while
          it still holds a conflict marker, and a resolved file that does not conflict is merged as any other.
        - **A file named ``resolved`` that drops lines ``develop`` added is refused** (``AddedLines``, L-146), and
          nothing changes: a copy written before ``develop`` gained them would otherwise delete them, as T3.10's
          READMEs did. The person merges them in and runs again.
        - **Only READMEs left in conflict are written with their markers when asked** (``mark_readmes``, L-126): each
          ticket adds its own lines to a README, and ``develop`` adds others beside them, so the three-way merge and
          ``MergeableFiles`` leave the lines both sides changed, such as the sentence of the graph's most connected
          nodes, or the entries both added next to one line both changed. Nothing moves: each such README gets the
          merge with its conflict markers in its working copy, for the integrator to keep both sides, and the move is
          run again with it named ``resolved``. A conflict in any other file, or a README one side deleted, changes
          nothing, as before.
        - **Every file written keeps the mode the target gives it** (L-159): ``write_bytes`` creates a new file with
          the ordinary mode, so a script ``develop`` added as executable reached the tickets' homes as an ordinary
          file, and T6.09's ``finish`` committed ``100755 -> 100644`` for a file it never changed (#471).
    """

    CONFLICT_MARKERS: ClassVar[Tuple[bytes, ...]] = (b"<<<<<<< ", b"\n=======\n", b">>>>>>> ")
    README: ClassVar[str] = "README.md"
    READMES_KEY: ClassVar[str] = "readmes"
    MARK_LABELS: ClassVar[Tuple[str, str, str]] = ("ticket", "base", "develop")
    EXECUTABLE_MODE: ClassVar[str] = "100755"
    MODES_CHUNK: ClassVar[int] = 500
    PERSON_KEY: ClassVar[str] = "person_kept"
    PERSON_OVER_KEY: ClassVar[str] = "person_kept_over_develop"

    def __init__(
        self,
        git: Optional[TicketGit] = None,
        trees: Optional[GitTrees] = None,
        states: Optional[TicketStates] = None,
        homes: Optional[TicketHomes] = None,
        derived: Optional[DerivedFiles] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the access to the shared branch.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            trees (Optional[GitTrees]): Writes the trees and patches. Defaults to new ones on ``git``.
            states (Optional[TicketStates]): Reads and writes the states. Defaults to new ones on ``git``.
            homes (Optional[TicketHomes]): Finds the homes. Defaults to new ones on ``git``.
            derived (Optional[DerivedFiles]): The files that belong to no ticket. Defaults to new ones.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.trees = trees if trees else GitTrees(self.git)
        self.states = states if states else TicketStates(self.git)
        self.homes = homes if homes else TicketHomes(self.git)
        self.derived = derived if derived else DerivedFiles()
        self.mergeable = MergeableFiles()
        self.added = AddedLines(self.git)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _holds_markers(self, content: Optional[bytes]) -> bool:
        """Tell whether a file holds a conflict marker.

        Args:
            content (Optional[bytes]): The file's content, or ``None`` when there is no file.

        Returns:
            bool: ``True`` when the content holds a line git writes in a file it could not merge.
        """
        return content is not None and any(marker in content for marker in self.CONFLICT_MARKERS)

    def _is_generated(self, name: str) -> bool:
        """Tell whether a file is written again from others, so that the target's version replaces a ticket's.

        Args:
            name (str): The file, relative to the checkout.

        Returns:
            bool: ``True`` for a lock file, a derived file or a file of a graph folder.
        """
        locks = {lock for lock, _, _ in LockRebuilder.LOCK_FILES}
        return name in locks or self.derived.is_derived(name) or self.mergeable.is_generated(name)

    def _conflict_message(
        self, conflicts: Dict[str, Tuple[Optional[bytes], Optional[bytes], Optional[bytes]]], person: Set[str]
    ) -> str:
        """Return the refusal of a move on conflicting files, naming those that belong to no running ticket.

        Args:
            conflicts (Dict[str, Tuple[Optional[bytes], Optional[bytes], Optional[bytes]]]): The conflicting files.
            person (Set[str]): The uncommitted files of no running ticket, the person's own (L-179).

        Returns:
            str: The message, one sentence per line of its source.
        """
        names = ", ".join(conflicts)
        own = [name for name in conflicts if name in person]
        theirs = ", ".join(own)
        self.logger.debug("%d conflicting files, %d of no running ticket.", len(conflicts), len(own))
        if not theirs:
            return (
                f"{self.git.DEVELOP} and the running tickets both changed these files and they do not merge: {names}. "  # noqa: E501
                f"Nothing was changed."
            )
        return (
            f"{self.git.DEVELOP} and the uncommitted work both changed these files and they do not merge: {names}. "  # noqa: E501
            f"These are the person's own, since they belong to no running ticket: {theirs}. "
            f"Nothing was changed."
        )

    def _kept(self, home: Path, name: str, ours: Optional[bytes], resolved: Set[str], moves: Tuple[str, str]) -> bool:
        """Tell whether a conflicting file keeps its working copy, because it was named resolved.

        Args:
            home (Path): The checkout.
            name (str): The file, relative to the checkout.
            ours (Optional[bytes]): Its working copy, or ``None`` when the checkout deleted it.
            resolved (Set[str]): The files named resolved.
            moves (Tuple[str, str]): The commit the checkout is at and the one it moves to.

        Returns:
            bool: ``True`` when the file was named resolved, holds no conflict marker and keeps every line the target
            added since the checkout's commit.

        Raises:
            SETicketTreeError: When a file named resolved still holds a conflict marker, or drops a line the target
                added (L-146).
        """
        if name not in resolved:
            return False
        if self._holds_markers(ours):
            self.logger.error("Refused follow-develop: %s still holds conflict markers.", name)
            raise SETicketTreeError(
                f"{name} is named resolved but still holds conflict markers. "  # noqa: E501
                f"Finish its merge, then run again."
            )
        if ours is not None:
            self.added.refuse_lost(home, moves[0], moves[1], name, ours, "resolved")
        self.logger.debug("Kept the working copy of %s, named resolved.", name)
        return True

    def _marked_readmes(
        self, home: Path, versions: Dict[str, Tuple[Optional[bytes], Optional[bytes], Optional[bytes]]]
    ) -> List[str]:
        """Write into each conflicting README its three-way merge with conflict markers, when only READMEs conflict.

        Args:
            home (Path): The checkout.
            versions (Dict[str, Tuple[Optional[bytes], Optional[bytes], Optional[bytes]]]): Each conflicting file,
                with its base version, its working copy and the target's version, ``None`` where there is no file.

        Returns:
            List[str]: The conflicting READMEs, sorted, or an empty list when another file conflicts, and then
            nothing is written.

        Notes:
            - A README that one side deleted is a conflict of another kind, which stops the move as any other file.
            - A README that already holds conflict markers, written by an earlier run and not resolved yet, is left as
              it is, never merged twice.
        """
        written: Dict[str, bytes] = {}
        for name, (base, ours, theirs) in versions.items():
            if PurePosixPath(name).name != self.README or ours is None or theirs is None:
                self.logger.debug("%s conflicts and is no README both sides kept: the move stops.", name)
                return []
            if self._holds_markers(ours):
                self.logger.debug("%s already holds conflict markers: left as it is.", name)
                continue
            found = self.mergeable.three_way(base or b"", ours, theirs, self.MARK_LABELS)
            if found is None:
                self.logger.warning("git merge-file could not merge %s: the move stops.", name)
                return []
            written[name] = found[1]
        for name, content in written.items():
            (home / name).write_bytes(content)
        self.logger.info("Wrote %d READMEs with their conflict markers, for the integrator.", len(written))
        return sorted(versions)

    def _follows(self, home: Path) -> bool:
        """Tell whether a ticket's own worktree can move to ``develop``: it holds no commit ``develop`` lacks.

        Args:
            home (Path): The ticket's own worktree.

        Returns:
            bool: True when the worktree may move.
        """
        start = self.shared_start(home)
        own = self.homes.follows_develop(home) and self.homes.checkout_of(home) == home
        holds = own and self.git.command(home, "merge-base", "--is-ancestor", "HEAD", start, check=False)[0] == 0
        self.logger.debug("%s may follow %s: %s.", home, start, holds)
        return holds

    def _clean_after(self, home: Path, removed: List[str]) -> List[str]:
        """Remove the bytecode of the removed Python files and the folders the removed files leave empty.

        Args:
            home (Path): The main checkout.
            removed (List[str]): The files removed, relative to the checkout.

        Returns:
            List[str]: The bytecode files and the folders (ending in ``/``) removed, relative to the checkout.

        Notes:
            Only what no work can hold goes: the ``__pycache__`` entries of a source that is gone, then each folder
            with nothing left in it. A folder that still holds any file, ignored or not, such as a ticket's new file,
            stays.
        """
        cleaned: List[str] = []
        folders: Set[Path] = set()
        for name in removed:
            path = home / name
            folders.add(path.parent)
            if path.suffix == ".py":
                cache = path.parent / "__pycache__"
                for stale in sorted(cache.glob(f"{path.stem}.*.pyc")):
                    stale.unlink(missing_ok=True)
                    cleaned.append(stale.relative_to(home).as_posix())
                folders.add(cache)
        for folder in sorted(folders, key=lambda path: len(path.parts), reverse=True):
            current = folder
            while current != home and current.is_dir() and not any(current.iterdir()):
                current.rmdir()
                cleaned.append(current.relative_to(home).as_posix() + "/")
                current = current.parent
        self.logger.debug("Removed %d stale caches and empty folders.", len(cleaned))
        return cleaned

    def _set_modes(self, home: Path, names: List[str]) -> int:
        """Give each written file the executable bit its index entry has, or take it away.

        Args:
            home (Path): The checkout, its index already at the target.
            names (List[str]): The files written, relative to the checkout.

        Returns:
            int: The number of files whose mode changed.

        Notes:
            - An executable file gets the execute bit wherever it can be read, as ``git checkout`` gives it; any
              other file loses it. A symbolic link or a missing file is left as it is.
        """
        changed = 0
        for start in range(0, len(names), self.MODES_CHUNK):
            chunk = names[start : start + self.MODES_CHUNK]
            listed = self.git.command(home, "ls-files", "--stage", "-z", "--", *chunk)[1]
            for entry in listed.split("\0"):
                meta, _, name = entry.partition("\t")
                path = home / name
                if not name or path.is_symlink() or not path.is_file():
                    continue
                current = stat.S_IMODE(path.stat().st_mode)
                wanted = (
                    current | ((current & 0o444) >> 2)
                    if meta.split(" ")[0] == self.EXECUTABLE_MODE
                    else current & ~0o111
                )
                if wanted != current:
                    os.chmod(path, wanted)
                    changed += 1
        self.logger.debug("Set the mode of %d of the %d files written.", changed, len(names))
        return changed

    ############################
    # Publicly Exposed Methods #
    ############################

    def shared_start(self, main: Path) -> str:
        """Return where the shared branch starts.

        Args:
            main (Path): The main checkout.

        Returns:
            str: ``origin/develop``, fetched, when there is a remote, else ``develop``.

        Notes:
            - **A fetch that fails is no failure** (TKT-24): it logs a warning, and the ``origin/develop`` already
              fetched is used.
        """
        self.logger.debug("Shared start: main %s.", main)
        if self.git.has_remote(main):
            remote_develop = f"{self.git.REMOTE}/{self.git.DEVELOP}"
            self.logger.debug("Fetching %s before reading it.", remote_develop)
            if self.git.command(main, "fetch", "--quiet", self.git.REMOTE, self.git.DEVELOP, check=False)[0] != 0:
                self.logger.warning("Could not fetch %s: using the one already fetched.", remote_develop)
            if self.git.command(main, "rev-parse", "--verify", "--quiet", remote_develop, check=False)[0] == 0:
                return remote_develop
        return self.git.DEVELOP

    def prepare(self, top: Path, ticket: str, mark_readmes: bool = False) -> JsonTypes.Object:
        """Put the main checkout on the shared branch and record where the ticket starts (TKT-16).

        Args:
            top (Path): The checkout the command runs in.
            ticket (str): The ticket ID.
            mark_readmes (bool): Whether an own worktree whose only conflicts with ``develop`` are READMEs gets their
                merge with conflict markers, instead of a refusal (L-126).

        Returns:
            JsonTypes.Object: The branch, the home, the base commit, the tree, the integrated tasks and the ticket's
            own files; or, when READMEs were written with their conflict markers, the branch, the home and those
            READMEs (``readmes``), the ticket's state left as it was.

        Raises:
            SETicketTreeError: When it runs in a worker worktree, when ``develop`` has changes, or when the main
                checkout is on another branch.
        """
        if self.homes.is_worker(top):
            self.logger.error("Refused prepare in a worker worktree.")
            raise SETicketTreeError("Run prepare in the main checkout, not in a worker worktree.")
        shared = self.homes.SHARED_BRANCH
        develop = self.git.DEVELOP
        home = self.homes.find_home(top, ticket)
        if home is None:
            home = self.git.main_checkout(top)
            branch = self.git.current_branch(home)
            others = [other for other in self.states.states_in(home) if other != ticket]
            if branch == develop:
                if not self.git.is_clean(home):
                    self.logger.error("Refused prepare: %s has changes.", develop)
                    raise SETicketTreeError(
                        f"{develop} has changes to tracked files in {home}: commit them on a feature branch or put "
                        f"them aside, then run again. The tickets work on {shared}."
                    )
                self.git.command(home, "checkout", "--quiet", "-B", shared, self.shared_start(home))
            elif branch == shared:
                start_point = self.shared_start(home)
                caught_up = self.git.command(home, "merge-base", "--is-ancestor", "HEAD", start_point, check=False)[0]
                if not others and caught_up == 0:
                    self.git.command(home, "merge", "--quiet", "--ff-only", start_point, check=False)
            else:
                self.logger.error("Refused prepare: the main checkout is on %s.", branch or "a detached HEAD")
                raise SETicketTreeError(
                    f"The main checkout is on {branch or 'a detached HEAD'}: the tickets work on {shared}, "
                    f"started from {develop}. Switch it to {develop} or {shared}, then run again."
                )
        elif self._follows(home):
            target = self.git.command(home, "rev-parse", self.shared_start(home))[1]
            moved = self.move_to(home, target, mark_readmes=mark_readmes)
            if moved.get(self.READMES_KEY):
                self.logger.warning("%s waits for its READMEs to be merged with %s.", ticket, target)
                return {
                    "branch": self.git.current_branch(home),
                    "home": str(home),
                    self.READMES_KEY: moved[self.READMES_KEY],
                }
        state = self.states.load_state(home, ticket)
        if not state.get("base"):
            state["base"] = self.git.head(home)
        if self.homes.find_home(top, ticket) is None and self.states.PATHS_KEY not in state:
            state[self.states.PATHS_KEY] = [self.states.ticket_folder(ticket)]
        state["tree"] = self.trees.snapshot(home)
        state["home"] = str(home)
        self.states.save_state(home, ticket, state)
        patch = self.states.state_dir(home, ticket) / self.states.INTEGRATED_PATCH
        self.trees.write_patch(home, str(state["base"]), str(state["tree"]), patch)
        self.logger.info("Prepared %s in %s.", ticket, home)
        return {
            "branch": self.git.current_branch(home),
            "home": str(home),
            "base": state["base"],
            "tree": state["tree"],
            "integrated": list(self.states.current_ids(home, ticket, state)),
            "paths": list(self.states.ticket_paths(state, ticket)),
        }

    def follow_develop(
        self, top: Path, resolved: Optional[List[str]] = None, mark_readmes: bool = False
    ) -> JsonTypes.Object:
        """Move the shared branch to ``origin/develop``, keeping every running ticket's uncommitted work (TKT-16).

        Args:
            top (Path): A checkout of the repository.
            resolved (Optional[List[str]]): The files, relative to the checkout, already merged with ``develop`` by
                hand, whose working copy is kept when they conflict.
            mark_readmes (bool): Whether READMEs that are the only conflicts get their merge with conflict markers,
                instead of a refusal (L-126).

        Returns:
            JsonTypes.Object: Whether the branch moved, its head, and, once moved, the files written (``updated``),
            the files ``develop`` deleted or moved away that were removed from the checkout (``removed``), the stale
            bytecode and empty folders removed after them (``cleaned``), the derived files written again
            (``derived``), the files named resolved whose working copy was kept (``kept``), and the open tickets.
            When READMEs were written with their conflict markers, the branch did not move and they are listed
            under ``readmes``.

        Raises:
            SETicketTreeError: When the main checkout is not on the shared branch, when the branch holds commits
                ``develop`` lacks, when ``develop`` and the running tickets changed a file in ways that conflict, or
                when a file named resolved still holds a conflict marker.
        """
        home = self.homes.checkout_of(top)
        shared = self.git.current_branch(home) if home == top else self.homes.SHARED_BRANCH
        develop = self.git.DEVELOP
        if not self.homes.follows_develop(home):
            shared = self.homes.SHARED_BRANCH
            self.logger.error("Refused follow-develop: the main checkout is not on %s.", shared)
            raise SETicketTreeError(f"The main checkout is not on {shared}: there is no shared branch to move.")
        target = self.git.command(home, "rev-parse", self.shared_start(home))[1]
        current = self.git.head(home)
        if (
            current != target
            and self.git.command(home, "merge-base", "--is-ancestor", current, target, check=False)[0] != 0
        ):
            self.logger.error("Refused follow-develop: %s holds commits of its own.", shared)
            raise SETicketTreeError(
                f"{shared} holds commits {develop} does not have yet: let their pull request merge, then run again."
            )
        return self.move_to(home, target, resolved, mark_readmes)

    def record_states(self, home: Path, target: str) -> List[str]:
        """Record a new start for every ticket that lives in a checkout, once its branch moved to ``target``.

        Args:
            home (Path): The checkout, the main one or a ticket's own worktree.
            target (str): The commit the branch moved to.

        Returns:
            List[str]: The tickets whose state was recorded again, sorted.

        Notes:
            - Each ticket's ``base`` becomes ``target`` and its ``tree`` the checkout as it is now, with the patch of
              its integrated work written again between them, as ``integrate`` does: otherwise the patch would hold
              every change of ``develop`` since the old start.
        """
        tickets = self.states.states_in(home)
        for ticket in tickets:
            state = self.states.load_state(home, ticket)
            state["base"] = target
            state["tree"] = self.trees.snapshot(home)
            self.states.save_state(home, ticket, state)
            patch = self.states.state_dir(home, ticket) / self.states.INTEGRATED_PATCH
            self.trees.write_patch(home, target, str(state["tree"]), patch)
        self.logger.info("Recorded %d tickets of %s from %s.", len(tickets), home, target)
        return tickets

    def move_to(
        self, home: Path, target: str, resolved: Optional[List[str]] = None, mark_readmes: bool = False
    ) -> JsonTypes.Object:
        """Move the main checkout to a commit, keeping every running ticket's uncommitted work (TKT-16).

        Args:
            home (Path): The main checkout, on the shared branch.
            target (str): The commit sha to move to.
            resolved (Optional[List[str]]): The files, relative to the checkout, already merged by hand, whose
                working copy is kept when they conflict.
            mark_readmes (bool): Whether READMEs that are the only conflicts get their merge with conflict markers,
                instead of a refusal (L-126).

        Returns:
            JsonTypes.Object: Whether the branch moved, its head, and, once moved, the files written (``updated``),
            the files removed (``removed``), the stale bytecode and empty folders removed after them (``cleaned``),
            the derived files written again (``derived``), the files named resolved whose working copy was kept
            (``kept``), the uncommitted files of no running ticket left in the working copy (``person_kept``), those
            of them kept instead of the target's generated version (``person_kept_over_develop``), and the open
            tickets. When READMEs were written with their conflict markers, the branch did not move and they are
            listed under ``readmes``.

        Raises:
            SETicketTreeError: When the target and the running tickets changed a file in ways that conflict, or when
                a file named resolved still holds a conflict marker or drops a line the target added (L-146).

        Notes:
            - It does no ancestry check: the caller says the target is the right one.
        """
        shared = self.git.current_branch(home)
        develop = self.git.DEVELOP
        current = self.git.head(home)
        if current == target:
            self.logger.debug("%s is already at %s.", shared, target)
            return {"moved": False, "head": current}
        upstream = self.trees.changed_names(home, current, target)
        local = set(self.trees.changed_names(home, current, self.trees.snapshot(home)))
        person = set(self.states.unowned(home, sorted(local)))
        merged: Dict[str, Optional[bytes]] = {}
        conflicts: Dict[str, Tuple[Optional[bytes], Optional[bytes], Optional[bytes]]] = {}
        kept: List[str] = []
        over: List[str] = []
        caught_up: Set[str] = set()
        named = set(resolved or [])
        for name in upstream:
            theirs = self.trees.blob(home, target, name)
            generated = self._is_generated(name)
            if name not in local or (generated and name not in person):
                merged[name] = theirs
                continue
            base = self.trees.blob(home, current, name)
            ours = (home / name).read_bytes() if (home / name).is_file() else None
            if theirs == ours:
                caught_up.add(name)
                continue
            if generated:
                self.logger.warning("Kept the person's %s over %s's version: no running ticket owns it.", name, develop)
                over.append(name)
                continue
            result = (
                None if base is None or ours is None or theirs is None else self.trees.three_way(base, ours, theirs)
            )
            if result is None:
                result = self.mergeable.merge(name, base, ours, theirs)
            if result is not None:
                merged[name] = result
            elif self._kept(home, name, ours, named, (current, target)):
                kept.append(name)
            else:
                conflicts[name] = (base, ours, theirs)
        ignored = sorted(named - set(kept))
        if ignored:
            self.logger.info("Named resolved but not in conflict, merged as usual: %s", " ".join(ignored))
        readmes = self._marked_readmes(home, conflicts) if conflicts and mark_readmes else []
        if readmes:
            self.logger.warning("%s stays at %s: %d READMEs to merge.", shared, current, len(readmes))
            return {"moved": False, "head": current, self.READMES_KEY: list(readmes)}
        if conflicts:
            self.logger.error("Refused follow-develop: %d files conflict.", len(conflicts))
            raise SETicketTreeError(self._conflict_message(conflicts, person))
        self.git.command(home, "reset", "--quiet", "--mixed", target)
        removed: List[str] = []
        for name, content in merged.items():
            path = home / name
            if content is None:
                if path.is_file() or path.is_symlink():
                    path.unlink()
                    removed.append(name)
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
        self._set_modes(home, sorted(name for name, content in merged.items() if content is not None))
        cleaned = self._clean_after(home, removed)
        derived, notes = self.derived.refresh(home, sorted(local))
        if notes:
            self.logger.warning("%d derived files were not written again: %s", len(notes), " ".join(notes))
        tickets = self.record_states(home, target)
        written = sorted(name for name, content in merged.items() if content is not None)
        own = sorted(person - caught_up)
        if own:
            self.logger.info("Kept %d uncommitted files of no running ticket: %s", len(own), " ".join(own))
        self.logger.info("Moved %s to %s, %d files updated, %d removed.", shared, target, len(written), len(removed))
        return {
            "moved": True,
            "head": target,
            "updated": list(written),
            "removed": list(sorted(removed)),
            "cleaned": list(cleaned),
            "derived": list(derived),
            "kept": list(sorted(kept)),
            self.PERSON_KEY: list(own),
            self.PERSON_OVER_KEY: list(sorted(over)),
            "tickets": list(tickets),
        }

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import Dict, List, Optional, Set

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.start.start_rule import StartRule
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates


class TicketTracker:
    """The files the coordinator adds to a ticket by hand: a fix of its own, outside the plan (TKT-5, TKT-19).

    Attributes:
        git (TicketGit): Runs git.
        states (TicketStates): Reads and writes the tickets' states.
        homes (TicketHomes): Finds the tickets' homes.
        rule (StartRule): The start rule, whose file locks say which files another open ticket holds.
        logger (Logger): Logger instance.

    Notes:
        - ``integrate`` adds to a ticket's own files only those its tasks handed off. **A file the coordinator (the
          person's session, never a worker) changes in the home to unblock the ticket** (a backlog line in
          ``pyproject.toml``) is no task's: unless ``track`` adds it, the verifier's clean tree, ``diff``, ``changes``
          and ``finish`` leave it out, and the ticket's one commit lacks it (gap 11 of T1.17).
        - A file another open ticket holds (its folder, the files its tasks changed, or the files of its plan, with
          the lock files they imply) is refused, as the start rule's file lock refuses it (TKT-16): ``finish`` commits
          a file whole, so it would carry the other ticket's changes too. A refusal adds nothing at all.
        - Run again on the same files, it adds nothing twice (TKT-23).
        - ``adopt`` records through ``track`` the files it gives to a task (L-108): otherwise the clean tree of the
          checks and ``finish`` would leave them out.
    """

    def __init__(
        self,
        git: Optional[TicketGit] = None,
        states: Optional[TicketStates] = None,
        homes: Optional[TicketHomes] = None,
        rule: Optional[StartRule] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the tracking of the coordinator's files.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            states (Optional[TicketStates]): Reads and writes the states. Defaults to new ones on ``git``.
            homes (Optional[TicketHomes]): Finds the homes. Defaults to new ones on ``git``.
            rule (Optional[StartRule]): The start rule. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.states = states if states else TicketStates(self.git)
        self.homes = homes if homes else TicketHomes(self.git)
        self.rule = rule if rule else StartRule()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _normalised(self, home: Path, path: str) -> str:
        """Return a path given on the command line as the repository names it, refusing one that names no file.

        Args:
            home (Path): The ticket's home.
            path (str): The path, relative to the repository root, absolute under the home or in a worker worktree.

        Returns:
            str: The repository path, without ``./``, a trailing slash or a worker worktree prefix.

        Raises:
            SETicketTreeError: When the path is empty, outside the repository, inside ``.git`` or still under
                ``.claude/worktrees/``, or names a file that is neither in the home nor in ``HEAD``.

        Notes:
            - **A path is read as the repository names it first** (``RepositoryPath``, TKT-5, L-172): a worker
              worktree's ``.claude/worktrees/<name>/mkdocs.yml`` is tracked as ``mkdocs.yml``. Stored as given, it
              named a file of the home that git ignores, and ``finish`` exited 1 on ``git add`` (T9.15).
        """
        found = self.states.paths.relative(home, path) if path.strip() else None
        parts = PurePosixPath(found).parts if found else ()
        name = "/".join(parts)
        worktrees = self.states.paths.WORKTREES
        if not name or parts[0] == ".git" or parts[: len(worktrees)] == worktrees:
            self.logger.error("Refused to track %r: not a path of the repository.", path)
            raise SETicketTreeError(
                f"Invalid path: {path!r}. "  # noqa: E501
                "Must be a file or folder of the repository, relative to its root."
            )
        if not self.names_a_file(home, name):
            self.logger.error("Refused to track %s: no such file.", name)
            raise SETicketTreeError(
                f"No such file: {name}. "  # noqa: E501
                "Must exist in the ticket's home or in HEAD."
            )
        return name

    def _holders(self, home: Path, ticket: str, names: Set[str]) -> Dict[str, List[str]]:
        """Return every other open ticket that holds one of the files, with those it holds.

        Args:
            home (Path): The ticket's home.
            ticket (str): The ticket the files would be added to.
            names (Set[str]): The files.

        Returns:
            Dict[str, List[str]]: Each other open ticket with the files it holds, in ID order.
        """
        main = self.git.main_checkout(home)
        mine = self.rule.plans.with_lock_files(names)
        found: Dict[str, List[str]] = {}
        for other in self.rule.ledger.open_tickets(main):
            if other == ticket:
                continue
            held = self.rule.plans.held_files(main, other) | {self.states.ticket_folder(other)}
            shared = self.rule.shared_files(mine, held)
            if self.homes.home_of(main, other) != home:
                shared = self.rule.mergeable.locking(shared)
            if shared:
                found[other] = shared
        self.logger.debug("%d other open tickets hold one of the %d files.", len(found), len(names))
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def names_a_file(self, home: Path, name: str) -> bool:
        """Return whether a path names a file or folder of the ticket's home or of ``HEAD``, a deleted one included.

        Args:
            home (Path): The ticket's home.
            name (str): The path, relative to the repository root.

        Returns:
            bool: True when the path is in the home or in ``HEAD``.
        """
        found = (home / name).exists() or not self.git.command(home, "cat-file", "-e", f"HEAD:{name}", check=False)[0]
        self.logger.debug("%s names a file: %s.", name, found)
        return found

    def track(self, top: Path, ticket: str, paths: List[str]) -> JsonTypes.Object:
        """Add files the coordinator changed to the ticket's own files, all of them or none.

        Args:
            top (Path): The checkout the command runs in.
            ticket (str): The ticket ID.
            paths (List[str]): The files and folders, relative to the repository root.

        Returns:
            JsonTypes.Object: The ticket, the files added and those it already owned.

        Raises:
            SETicketTreeError: When it runs in a worker worktree, when the ticket is not prepared, when a path names
                no file of the repository, or when another open ticket holds one of the files.
        """
        home = self.homes.require_home(top, ticket)
        if not (self.states.state_dir(home, ticket) / self.states.STATE_FILE).is_file():
            self.logger.error("Refused to track files for %s: it is not prepared.", ticket)
            raise SETicketTreeError(f"{ticket} is not open: run prepare first, then track its files.")
        names = sorted({self._normalised(home, path) for path in paths})
        state = self.states.load_state(home, ticket)
        recorded = state.get(self.states.PATHS_KEY)
        if not isinstance(recorded, list):
            self.logger.debug("%s owns the whole checkout: nothing to add.", ticket)
            return {"ticket": ticket, "added": [], "already": list(names)}
        owned = self.states.ticket_paths(state, ticket)
        already = [name for name in names if self.states.owner_of(name, {path: ticket for path in owned})]
        added = [name for name in names if name not in already]
        holders = self._holders(home, ticket, set(added))
        if holders:
            held = "; ".join(f"{other} holds {', '.join(files)}" for other, files in holders.items())
            self.logger.error("Refused to track %d files for %s: other open tickets hold them.", len(added), ticket)
            raise SETicketTreeError(
                f"Another open ticket holds these files: {held}. "  # noqa: E501
                "Nothing was added. "
                "Make the change in that ticket, or wait until it is finished (TKT-16)."
            )
        if added:
            state[self.states.PATHS_KEY] = list(sorted({*(str(path) for path in recorded), *added}))
            self.states.save_state(home, ticket, state)
        self.logger.info("Tracked %d new files for %s, %d already its own.", len(added), ticket, len(already))
        return {"ticket": ticket, "added": list(added), "already": list(already)}

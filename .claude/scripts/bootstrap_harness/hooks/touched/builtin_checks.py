from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.check_tools import CheckTools
from bootstrap_harness.hooks.touched.interface.pinned_imports import PinnedImports
from bootstrap_harness.hooks.touched.touched_scripts import TouchedScripts
from bootstrap_harness.hooks.touched.worker_changes import WorkerChanges
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates


class BuiltinChecks:
    """The checks of the catalogue that the hook makes itself: ``ownership``, ``structure`` and ``interface``.

    Attributes:
        scripts (TouchedScripts): Gives the parts of the verifier's checks.
        changes (WorkerChanges): Reads the worker's worktree.
        notes (List[str]): The notes for the person, in the order they arise: the hook prints them on stderr.
        states (TicketStates): Reads the files the open tickets own.
        pinned (PinnedImports): Reads the imports of the worker's tests against the plan.
        logger (Logger): Logger instance.

    Notes:
        - They apply to a ticket's worker only (``ticket_tree.py start`` recorded its ticket): no other worktree is
          integrated.
        - ``ownership``: a file another open ticket owns, which ``integrate`` would refuse.
        - ``structure``: a folder over the limit of ``AGENT.md`` once the open tickets are merged, counted as
          ``checks.py``'s ``structure with open tickets`` counts it in the verifier.
        - ``interface``: a name of ``src/`` the worker's tests import that neither its tree nor the plan pins (TKT-4,
          L-181).
    """

    def __init__(
        self,
        scripts: TouchedScripts,
        changes: WorkerChanges,
        notes: List[str],
        states: Optional[TicketStates] = None,
        pinned: Optional[PinnedImports] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the checks.

        Args:
            scripts (TouchedScripts): Gives the parts of the verifier's checks.
            changes (WorkerChanges): Reads the worker's worktree.
            notes (List[str]): The notes for the person, shared with the other parts of the hook.
            states (Optional[TicketStates]): Reads the files the open tickets own. Defaults to a new one.
            pinned (Optional[PinnedImports]): Reads the imports of the worker's tests. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.scripts = scripts
        self.changes = changes
        self.notes = notes
        self.states = states if states else TicketStates()
        self.pinned = pinned if pinned else PinnedImports()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def open_ticket_owners(self, top: Path, ticket: str) -> Optional[Dict[str, str]]:
        """Return every file or folder another open ticket owns, with that ticket (TKT-16).

        Args:
            top (Path): The worker's worktree.
            ticket (str): The worker's ticket.

        Returns:
            Optional[Dict[str, str]]: Each file or folder with its owner, empty for a worker of no ticket, or ``None``
            when the states of the open tickets cannot be read.
        """
        if not ticket:
            self.logger.debug("The worker has no ticket: no other open ticket holds its files.")
            return {}
        try:
            return self.states.owners_of_files(top, ticket)
        except (SETicketTreeError, OSError, ValueError) as error:
            self.logger.info("The files of the open tickets are unknown (%s).", type(error).__name__)
            return None

    def ownership_problems(self, top: Path, ticket: str, own: List[str]) -> List[Tuple[str, str]]:
        """Return the worker's files that another open ticket owns: ``integrate`` would refuse them (TKT-16).

        Args:
            top (Path): The worker's worktree.
            ticket (str): The worker's ticket.
            own (List[str]): The worker's own files.

        Returns:
            List[Tuple[str, str]]: Each such file, with the problem.
        """
        owners = self.open_ticket_owners(top, ticket)
        if owners is None:
            self.notes.append("note: the files of the open tickets are unknown.")
            return []
        found = []
        for name in own:
            other = self.states.owner_of(name, owners)
            if other:
                found.append((name, f"{name} belongs to the open ticket {other}: integrate will refuse it (TKT-16)."))
        self.logger.debug("%d files of the worker belong to another open ticket.", len(found))
        return found

    def structure_problems(
        self, top: Path, ticket: str, own: List[str], checks: Optional[CheckTools]
    ) -> List[Tuple[str, str]]:
        """Return the worker's Python files in a folder over the limit once the other open tickets are merged.

        Args:
            top (Path): The worker's worktree.
            ticket (str): The worker's ticket.
            own (List[str]): The worker's own files.
            checks (Optional[CheckTools]): The parts of the verifier's checks, when given.

        Returns:
            List[Tuple[str, str]]: Each such file, with the problem.

        Notes:
            The folder is counted from the worker's tree (``HEAD``, the ticket's earlier waves and the worker's own
            files) with every other open ticket's files.
        """
        if checks is None or not (top / checks.counts.CONVENTION_RULES).is_file():
            return []
        main = checks.repository.main_checkout(top)
        others = {name: files for name, files in checks.repository.open_ticket_files(main).items() if name != ticket}
        tree = self.changes.snapshot(top)
        if not others or not tree:
            return []
        files = set(self.changes.git(top, "ls-tree", "-r", "--name-only", tree)[1].splitlines())
        holders: Dict[str, List[str]] = {}
        for other, paths in others.items():
            for path in paths:
                holders.setdefault(path, []).append(other)
                if (main / path).is_file():
                    files.add(path)
                else:
                    files.discard(path)
        limit = checks.counts.load_convention_rules(top).FOLDER_LIMIT
        found: List[Tuple[str, str]] = []
        for folder, paths in sorted(checks.counts.python_file_counts(sorted(files), top).items()):
            mine = [path for path in paths if path in own]
            tickets = sorted({other for path in paths for other in holders.get(path, [])})
            if len(paths) <= limit or not mine or not tickets:
                continue
            text = (
                f"{folder} would hold {len(paths)} Python files once the open tickets {', '.join(tickets)} are merged. "  # noqa: E501
                f"The limit is {limit} (AGENT.md, File shape)."
            )
            found += [(path, text) for path in mine]
        self.logger.debug("%d files of the worker are in a folder over the limit.", len(found))
        return found

    def interface_problems(self, top: Path, ticket: str, own: List[str]) -> List[Tuple[str, str]]:
        """Return the worker's tests that import a name of ``src/`` neither its tree nor the plan pins (TKT-4).

        Args:
            top (Path): The worker's worktree.
            ticket (str): The worker's ticket.
            own (List[str]): The worker's own files.

        Returns:
            List[Tuple[str, str]]: Each such test, with the problem.
        """
        found = self.pinned.problems(top, ticket, own)
        if found:
            self.logger.info("%d imports of the worker's tests are pinned by nothing.", len(found))
        return found

from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.github.branches.models.branch_kind import BranchKind
from bootstrap_harness.github.branches.models.branch_verdict import BranchVerdict
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates
from bootstrap_harness.tickets.tree.work.worker_tree import WorkerTree


class TaskWorktrees:
    """Keeps the last worker worktree of each task of an open ticket that is not integrated (TKT-25, TKT-27).

    Attributes:
        KEPT_PREFIX (str): The start of the reason of a worktree kept.
        HAND_OFF_FOLDERS (Tuple[str, ...]): The folders of the hand-off records, in the order they are read.
        git (TicketGit): Runs git.
        states (TicketStates): The states and hand-offs of the running tickets.
        logger (Logger): Logger instance.

    Notes:
        - Why (REQ-T06-11): the work of a killed run is never lost, so no task not integrated loses its last worktree.
        - A worktree whose task no hand-off record names is kept on its own, as a task unknown.
        - "Last" is the worktree whose ``erp-ticket`` marker is the latest.
        - Every verdict it does not keep is returned unchanged (D47).
    """

    KEPT_PREFIX: ClassVar[str] = "the last worktree of a task not integrated"
    HAND_OFF_FOLDERS: ClassVar[Tuple[str, ...]] = (TicketStates.PENDING, TicketStates.APPLIED, TicketStates.REFUSED)

    def __init__(
        self, git: Optional[TicketGit] = None, states: Optional[TicketStates] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the keeper.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            states (Optional[TicketStates]): The states. Defaults to one on the same git.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.states = states if states else TicketStates(self.git)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _marker_time(self, worktree: Path) -> float:
        """Return the modification time of a worktree's ticket marker.

        Args:
            worktree (Path): The worktree.

        Returns:
            float: The time, or 0 when the marker cannot be read.
        """
        try:
            return (self.git.git_dir(worktree) / WorkerTree.TICKET_FILE).stat().st_mtime
        except OSError:
            self.logger.debug("No readable marker in %s.", worktree)
            return 0.0

    def _candidate(self, main: Path, verdict: BranchVerdict, open_ids: Set[str]) -> Optional[Tuple[str, Optional[str]]]:
        """Return the ticket and task of a verdict that may be kept.

        Args:
            main (Path): The main checkout.
            verdict (BranchVerdict): The verdict.
            open_ids (Set[str]): The open tickets.

        Returns:
            Optional[Tuple[str, Optional[str]]]: The ticket and its task, or ``None`` when it is no candidate.
        """
        worktree = verdict.worktree
        if verdict.remote or verdict.folder is not None or worktree is None or not worktree.is_dir():
            return None
        if not verdict.name.startswith(TicketHomes.WORKTREE_BRANCH_PREFIX):
            return None
        ticket = self.ticket_of(worktree)
        if ticket is None or ticket not in open_ids:
            return None
        task = self.task_of(main, ticket, worktree, verdict.name)
        integrated = self.states.current_ids(main, ticket, self.states.load_state(main, ticket))
        if task is not None and task in integrated:
            self.logger.debug("Worktree %s: task %s is integrated.", worktree, task)
            return None
        return ticket, task

    def _read_record(self, path: Path) -> Optional[JsonTypes.Object]:
        """Read one hand-off record.

        Args:
            path (Path): The record.

        Returns:
            Optional[JsonTypes.Object]: The record, or ``None`` when it is unreadable.
        """
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            self.logger.warning("Unreadable hand-off record %s: %s.", path, type(error).__name__)
            return None
        if not isinstance(loaded, dict):
            self.logger.warning("Unreadable hand-off record %s: not an object.", path)
            return None
        return loaded

    ############################
    # Publicly Exposed Methods #
    ############################

    def ticket_of(self, worktree: Path) -> Optional[str]:
        """Return the ticket a worker worktree started for.

        Args:
            worktree (Path): The worktree.

        Returns:
            Optional[str]: The ticket, or ``None`` when the marker is missing, unreadable or no ticket ID.
        """
        try:
            text = (self.git.git_dir(worktree) / WorkerTree.TICKET_FILE).read_text(encoding="utf-8").strip()
        except OSError:
            self.logger.debug("No readable ticket marker in %s.", worktree)
            return None
        return text if self.states.TICKET_PATTERN.match(text) else None

    def task_of(self, main: Path, ticket: str, worktree: Path, branch: str) -> Optional[str]:
        """Return the task a hand-off record attributes to a worktree.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.
            worktree (Path): The worktree.
            branch (str): Its branch.

        Returns:
            Optional[str]: The task of the first record naming the worktree or the branch, or ``None``.
        """
        base = self.states.state_dir(main, ticket)
        resolved = worktree.resolve()
        for folder in self.HAND_OFF_FOLDERS:
            for path in sorted((base / folder).glob("*.json")):
                record = self._read_record(path)
                if record is None:
                    continue
                named = record.get("worktree")
                task = record.get("task")
                same_tree = isinstance(named, str) and Path(named).resolve() == resolved
                if (same_tree or record.get("branch") == branch) and isinstance(task, str):
                    self.logger.debug("Worktree %s belongs to task %s.", worktree, task)
                    return task
        return None

    def keep(self, main: Path, verdicts: List[BranchVerdict], open_ids: Set[str]) -> List[BranchVerdict]:
        """Keep the last worktree of each task not integrated.

        Args:
            main (Path): The main checkout.
            verdicts (List[BranchVerdict]): The verdicts of the cleanup.
            open_ids (Set[str]): The open tickets.

        Returns:
            List[BranchVerdict]: The verdicts, same length and order, the last worktrees kept.
        """
        groups: Dict[Tuple[str, str, str], List[Tuple[float, str, int, str, Optional[str]]]] = {}
        for index, verdict in enumerate(verdicts):
            found = self._candidate(main, verdict, open_ids)
            if found is None or verdict.worktree is None:
                continue
            ticket, task = found
            key = (ticket, "task", task) if task is not None else (ticket, "tree", str(verdict.worktree.resolve()))
            entry = (self._marker_time(verdict.worktree), str(verdict.worktree), index, ticket, task)
            groups.setdefault(key, []).append(entry)
        result = list(verdicts)
        for members in groups.values():
            latest = max(members, key=lambda member: (member[0], member[1]))
            index, ticket, task = latest[2], latest[3], latest[4]
            last = verdicts[index]
            if not last.deletable:
                self.logger.debug("Worktree %s is not deletable already.", last.worktree)
                continue
            reason = f"{self.KEPT_PREFIX}: {ticket} {task or 'task unknown'}, kept until it is integrated"
            result[index] = BranchVerdict(
                last.name, BranchKind.OPEN, reason, remote=False, worktree=last.worktree, own_kind=last.kind
            )
            self.logger.info("Kept worktree %s of %s %s.", last.worktree, ticket, task or "task unknown")
        return result

    def kept(self, verdicts: List[BranchVerdict]) -> List[BranchVerdict]:
        """Return the verdicts of the worktrees kept.

        Args:
            verdicts (List[BranchVerdict]): The verdicts.

        Returns:
            List[BranchVerdict]: Those whose reason starts with ``KEPT_PREFIX``, in order.
        """
        return [verdict for verdict in verdicts if verdict.reason.startswith(self.KEPT_PREFIX)]

from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.github.branches.models.worker_use import WorkerUse
from bootstrap_harness.tickets.start.live_workflows import LiveWorkflows
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates


class WorkerUsage:
    """The reading of what still uses the workers' worktrees: locks, workflow runs and pending hand-offs (TKT-25).

    Attributes:
        LOCKED_LINE (str): How ``git worktree list --porcelain`` marks a locked worktree.
        git (TicketGit): Runs git.
        states (TicketStates): Finds the hand-offs of each open ticket.
        workflows (LiveWorkflows): Tells the workflow runs that still run.
        logger (Logger): Logger instance.

    Notes:
        - **A worker's branch is kept only while its worktree is in use**: Claude Code locks the worktree while its
          agent runs, its workflow run still runs, or a pending hand-off of an open ticket names it. Before, every
          worker's branch was kept while any ticket was open, and tickets are almost always open: the main checkout
          held about 110 worktrees of finished runs.
        - It is read once per classification, not once per branch: the journals of every run are read here.
    """

    LOCKED_LINE: ClassVar[str] = "locked"

    def __init__(
        self,
        git: Optional[TicketGit] = None,
        states: Optional[TicketStates] = None,
        workflows: Optional[LiveWorkflows] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reading.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            states (Optional[TicketStates]): Finds the hand-offs. Defaults to one on ``git``.
            workflows (Optional[LiveWorkflows]): Tells the runs that still run. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.states = states if states else TicketStates(self.git)
        self.workflows = workflows if workflows else LiveWorkflows()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _locked(self, main: Path) -> Set[Path]:
        """Return the worktrees that ``git worktree lock`` holds.

        Args:
            main (Path): The main checkout.

        Returns:
            Set[Path]: The worktrees, resolved.
        """
        self.logger.debug("Listing the locked worktrees of %s.", main)
        found: Set[Path] = set()
        path: Optional[Path] = None
        for line in self.git.command(main, "worktree", "list", "--porcelain")[1].splitlines():
            if line.startswith(TicketGit.WORKTREE_LINE):
                path = Path(line[len(TicketGit.WORKTREE_LINE) :])
            elif path is not None and line.split(" ", 1)[0] == self.LOCKED_LINE:
                found.add(path.resolve())
        return found

    def _hand_offs(self, main: Path, open_ids: Set[str]) -> Tuple[Set[Path], Set[str]]:
        """Return the worktrees and branches that the pending hand-offs of the open tickets name.

        Args:
            main (Path): The main checkout.
            open_ids (Set[str]): The tickets that are open.

        Returns:
            Tuple[Set[Path], Set[str]]: The worktrees, resolved, and the branches, as their records write them.
        """
        trees: Set[Path] = set()
        branches: Set[str] = set()
        for ticket in sorted(open_ids):
            pending = self.states.state_dir(main, ticket) / TicketStates.PENDING
            for record in sorted(pending.glob("*.json")) if pending.is_dir() else []:
                try:
                    meta = json.loads(record.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    self.logger.warning("The hand-off record %s cannot be read: skipped.", record)
                    continue
                if not isinstance(meta, dict):
                    continue
                worktree, branch = str(meta.get("worktree", "")), str(meta.get("branch", ""))
                if worktree:
                    trees.add(Path(worktree).resolve())
                if branch:
                    branches.add(branch)
        return trees, branches

    ############################
    # Publicly Exposed Methods #
    ############################

    def in_use(self, main: Path, open_ids: Set[str]) -> WorkerUse:
        """Return what still uses the workers' worktrees.

        Args:
            main (Path): The main checkout.
            open_ids (Set[str]): The tickets that are open.

        Returns:
            WorkerUse: The locked worktrees, the runs that still run and the pending hand-offs.
        """
        trees, branches = self._hand_offs(main, open_ids)
        use = WorkerUse(
            locked=frozenset(self._locked(main)),
            runs=frozenset(self.workflows.running_runs(main)),
            handed_off_trees=frozenset(trees),
            handed_off_branches=frozenset(branches),
            tickets_open=bool(open_ids),
        )
        self.logger.debug(
            "%d locked worktrees, %d runs that still run, %d hand-offs pending.",
            len(use.locked),
            len(use.runs),
            len(trees),
        )
        return use

from __future__ import annotations

# Standard library imports
import json
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.tree.git.git_trees import GitTrees
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.git.worker_lfs import WorkerLfs
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates


class WorkerTree:
    """The two steps of a worker worktree: it starts from the ticket's work and hands its own changes off (TKT-5).

    Attributes:
        BASE_TREE_FILE (str): The marker, in the worktree's git directory, of the tree the worker started from.
        TICKET_FILE (str): The marker of the ticket the worker started for.
        git (TicketGit): Runs git.
        trees (GitTrees): Writes the trees and patches.
        states (TicketStates): Reads the tickets' states.
        homes (TicketHomes): Finds the tickets' homes.
        lfs (WorkerLfs): Turns the worker's Git LFS filter off.
        logger (Logger): Logger instance.

    Notes:
        - ``start`` copies the home's uncommitted work into a fresh worker worktree, and records the tree it starts
          from (``erp-base-tree``, also read by ``.claude/hooks/check_touched.py``). A worker created from another
          commit (``develop`` moved since the ticket started) is first moved to the home's commit.
        - ``handoff`` saves the worker's own changes, from that tree to its current files, as a patch in
          ``<git common dir>/erp/<ID>/pending/``. Run again after any later change, it replaces the patch.
    """

    BASE_TREE_FILE: ClassVar[str] = "erp-base-tree"
    TICKET_FILE: ClassVar[str] = "erp-ticket"

    def __init__(
        self,
        git: Optional[TicketGit] = None,
        trees: Optional[GitTrees] = None,
        states: Optional[TicketStates] = None,
        homes: Optional[TicketHomes] = None,
        lfs: Optional[WorkerLfs] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the steps of a worker.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            trees (Optional[GitTrees]): Writes the trees and patches. Defaults to new ones on ``git``.
            states (Optional[TicketStates]): Reads the states. Defaults to new ones on ``git``.
            homes (Optional[TicketHomes]): Finds the homes. Defaults to new ones on ``git``.
            lfs (Optional[WorkerLfs]): Turns the Git LFS filter off. Defaults to a new one on ``git``.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.trees = trees if trees else GitTrees(self.git)
        self.states = states if states else TicketStates(self.git)
        self.homes = homes if homes else TicketHomes(self.git)
        self.lfs = lfs if lfs else WorkerLfs(self.git)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def start_worker(self, top: Path, ticket: str) -> JsonTypes.Object:
        """Copy the home's uncommitted work into this worker worktree and record the tree it starts from.

        Args:
            top (Path): The worker worktree.
            ticket (str): The ticket ID.

        Returns:
            JsonTypes.Object: Whether it started, the tree it starts from, the home, the state of the LFS filter, the
            number of files copied, and the commit it moved from, if it moved.

        Raises:
            SETicketTreeError: When it runs outside a worker worktree, when the worktree already has changes, or when
                the copy differs from the ticket's work.
        """
        if not self.git.is_linked_worktree(top) or self.homes.find_home(top, ticket) == top:
            self.logger.error("Refused start outside a worker worktree.")
            raise SETicketTreeError(
                "Run start in a worker worktree, not in the main checkout or the ticket's worktree."
            )
        lfs = self.lfs.skip_lfs(top)
        folder = self.git.git_dir(top)
        marker = folder / self.BASE_TREE_FILE
        if marker.is_file() and (folder / self.TICKET_FILE).read_text(encoding="utf-8").strip() == ticket:
            self.logger.debug("The worker %s already started for %s.", top, ticket)
            return {
                "started": False,
                "base_tree": marker.read_text(encoding="utf-8").strip(),
                "note": "already started",
                "lfs": lfs,
            }
        home = self.homes.home_of(top, ticket)
        if self.trees.snapshot(top) != self.git.command(top, "rev-parse", "HEAD^{tree}")[1]:
            self.logger.error("Refused start: the worktree %s already has changes.", top)
            raise SETicketTreeError("This worktree already has changes: run start before changing anything.")
        moved_from = ""
        if self.git.head(top) != self.git.head(home):
            moved_from = self.git.head(top)
            self.git.command(top, "reset", "--hard", "--quiet", self.git.head(home))
        home_tree = self.trees.snapshot(home)
        with tempfile.TemporaryDirectory() as temporary:
            patch = Path(temporary) / "start.patch"
            self.trees.write_patch(home, self.git.head(home), home_tree, patch)
            if patch.stat().st_size:
                self.git.command(top, "apply", "--binary", "--whitespace=nowarn", str(patch))
        base_tree = self.trees.snapshot(top)
        if base_tree != home_tree:
            self.logger.error("Refused start: the copy of the work of %s differs from it.", ticket)
            raise SETicketTreeError("The copy of the ticket's work differs from it: check .gitignore and file modes.")
        marker.write_text(base_tree + "\n", encoding="utf-8")
        (folder / self.TICKET_FILE).write_text(ticket + "\n", encoding="utf-8")
        result: JsonTypes.Object = {"started": True, "base_tree": base_tree, "home": str(home), "lfs": lfs}
        result["files"] = len(self.trees.changed_names(top, "HEAD", base_tree))
        if moved_from:
            result["moved_from"] = moved_from
        self.logger.info("Started the worker %s for %s.", top, ticket)
        return result

    def hand_off(self, top: Path, ticket: str, task: str) -> JsonTypes.Object:
        """Save this worker's own changes as a patch for the integrator.

        Args:
            top (Path): The worker worktree.
            ticket (str): The ticket ID.
            task (str): The task ID.

        Returns:
            JsonTypes.Object: The record of the hand-off: the task, the worktree, its branch, the trees and the files.

        Raises:
            SETicketTreeError: When it runs outside a worker worktree that started.
        """
        marker = self.git.git_dir(top) / self.BASE_TREE_FILE
        if not self.git.is_linked_worktree(top) or not marker.is_file():
            self.logger.error("Refused handoff outside a started worker worktree.")
            raise SETicketTreeError("Run handoff in a worker worktree after start.")
        base_tree = marker.read_text(encoding="utf-8").strip()
        tree = self.trees.snapshot(top)
        pending = self.states.state_dir(top, ticket) / self.states.PENDING
        self.trees.write_patch(top, base_tree, tree, pending / f"{self.states.slug(task)}.patch")
        files = self.git.command(top, "diff", "--name-status", base_tree, tree)[1].splitlines()
        meta: JsonTypes.Object = {
            "task": task,
            "worktree": str(top),
            "branch": self.git.current_branch(top),
            "base_tree": base_tree,
            "tree": tree,
            "files": [line for line in files if line],
        }
        (pending / f"{self.states.slug(task)}.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
        self.logger.info("Handed off %s of %s.", task, ticket)
        return meta

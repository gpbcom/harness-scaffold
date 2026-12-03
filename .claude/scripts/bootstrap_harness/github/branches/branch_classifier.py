from __future__ import annotations

# Standard library imports
from dataclasses import replace
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set

# First-party imports
from bootstrap_harness.github.branches.branch_judge import BranchJudge
from bootstrap_harness.github.branches.models.branch_kind import BranchKind
from bootstrap_harness.github.branches.models.branch_verdict import BranchVerdict
from bootstrap_harness.github.branches.workers.worker_usage import WorkerUsage
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes


class BranchClassifier:
    """The verdict of every local branch, every branch on GitHub and every leftover ticket folder (TKT-25).

    Attributes:
        REMOTE_PREFIX (str): The prefix of the references of the branches on GitHub.
        git (TicketGit): Runs git.
        homes (TicketHomes): Finds the folder of the tickets' own worktrees.
        judge (BranchJudge): Judges one branch.
        workers (WorkerUsage): Reads what still uses the workers' worktrees.
        logger (Logger): Logger instance.

    Notes:
        - The branch checked out in the main checkout, and a branch another worktree has checked out (a worker's
          excepted), are open: someone works on them. Their verdict keeps, as ``own_kind``, the one their commits
          alone give.
        - A worker's branch is open while its worktree is in use, read once per classification (``WorkerUsage``).
    """

    REMOTE_PREFIX: ClassVar[str] = f"refs/remotes/{TicketGit.REMOTE}/"

    def __init__(
        self,
        git: Optional[TicketGit] = None,
        homes: Optional[TicketHomes] = None,
        judge: Optional[BranchJudge] = None,
        workers: Optional[WorkerUsage] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the classifier.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            homes (Optional[TicketHomes]): Finds the tickets' folder. Defaults to one on ``git``.
            judge (Optional[BranchJudge]): Judges one branch. Defaults to one on ``git``.
            workers (Optional[WorkerUsage]): Reads what uses the workers' worktrees. Defaults to one on ``git``.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.homes = homes if homes else TicketHomes(self.git)
        self.judge = judge if judge else BranchJudge(self.git)
        self.workers = workers if workers else WorkerUsage(self.git)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def classify(self, main: Path, ref: str, done: Set[str], open_ids: Set[str]) -> List[BranchVerdict]:
        """Return the verdict of every local branch, every branch on GitHub and every leftover ticket folder.

        Args:
            main (Path): The main checkout.
            ref (str): The reference of ``develop``.
            done (Set[str]): The tickets that are done.
            open_ids (Set[str]): The tickets that are open.

        Returns:
            List[BranchVerdict]: The local branches, then those on GitHub, then the leftover folders.
        """
        checked_out: Dict[str, Path] = {branch: path for path, branch in self.git.worktrees(main) if branch}
        current = self.git.command(main, "branch", "--show-current")[1]
        found: List[BranchVerdict] = []
        local = self.git.command(main, "for-each-ref", "--format=%(refname:short)", "refs/heads")[1].splitlines()
        use = self.workers.in_use(main, open_ids)
        for branch in sorted(local):
            path = checked_out.get(branch)
            worker = branch.startswith(TicketHomes.WORKTREE_BRANCH_PREFIX)
            in_use = use.reason(branch, path) if worker else None
            verdict = self.judge.judge(main, ref, branch, done, open_ids, remote=False, in_use=in_use)
            own_kind = verdict.kind if verdict.kind != BranchKind.OPEN else None
            if branch == current and verdict.kind not in (BranchKind.PROTECTED, BranchKind.OPEN):
                verdict = BranchVerdict(branch, BranchKind.OPEN, "checked out in the main checkout", own_kind=own_kind)
            if path is not None and path.resolve() != main.resolve():
                verdict = replace(verdict, worktree=path)
                if not worker and verdict.kind != BranchKind.PROTECTED:
                    verdict = BranchVerdict(
                        branch,
                        BranchKind.OPEN,
                        f"checked out in {path}: someone works on it",
                        worktree=path,
                        own_kind=own_kind,
                    )
            found.append(verdict)
        remote_refs = self.git.command(main, "for-each-ref", "--format=%(refname)", self.REMOTE_PREFIX)[1].splitlines()
        for refname in sorted(remote_refs):
            branch = refname[len(self.REMOTE_PREFIX) :]
            if branch == "HEAD" or branch in BranchJudge.PROTECTED:
                continue
            found.append(self.judge.judge(main, ref, branch, done, open_ids, remote=True))
        linked = {path.resolve() for path, _ in self.git.worktrees(main)}
        root = self.homes.tickets_root(main)
        if root.is_dir():
            for folder in sorted(root.iterdir()):
                if folder.is_dir() and folder.resolve() not in linked and folder.name in done:
                    found.append(
                        BranchVerdict(
                            folder.name,
                            BranchKind.SUPERSEDED,
                            "leftover folder of a done ticket: delete",
                            folder=folder,
                        )
                    )
        self.logger.info("Judged %d branches and folders against %s.", len(found), ref)
        return found

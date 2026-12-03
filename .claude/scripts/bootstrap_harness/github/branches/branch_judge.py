from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.github.branches.models.branch_kind import BranchKind
from bootstrap_harness.github.branches.models.branch_verdict import BranchVerdict
from bootstrap_harness.tickets.tree.finish.ticket_publisher import TicketPublisher
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates


class BranchJudge:
    """The verdict on one branch: protected, open, merged, integrated, superseded or live (TKT-25).

    Attributes:
        PROTECTED (Tuple[str, ...]): The branches that are never rebased, reset or deleted.
        PROTECTED_REASON (Dict[str, str]): Why each of them is protected.
        git (TicketGit): Runs git.
        logger (Logger): Logger instance.

    Notes:
        - A branch is judged against ``ref``, the reference of ``develop`` (``origin/develop`` when it exists).
        - **Only a 🌱 live branch is rebased**: a worker or ticket branch whose commits are all attempts of done
          tickets is superseded, and is deleted, never rebased.
    """

    PROTECTED: ClassVar[Tuple[str, ...]] = ("develop", "master", "main")
    PROTECTED_REASON: ClassVar[Dict[str, str]] = {
        "develop": "the base every branch is rebased on: it changes only through pull requests",
        "master": (
            "never rebased, reset or deleted: it changes only through a release or a hotfix pull request (TKT-15)"
        ),
        "main": "never rebased, reset or deleted",
    }

    def __init__(self, git: Optional[TicketGit] = None, logger: Optional[Logger] = None) -> None:
        """Create the judge.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def own_commits(self, main: Path, ref: str, branch: str) -> List[str]:
        """Return the subjects of the commits of ``branch`` whose change is not in ``ref`` (``git cherry``).

        Args:
            main (Path): The main checkout.
            ref (str): The reference of ``develop``.
            branch (str): The branch, or ``origin/<branch>``.

        Returns:
            List[str]: One subject per commit with a change of its own.
        """
        output = self.git.command(main, "cherry", "-v", ref, branch, check=False)[1]
        subjects = [line[2:].split(" ", 1)[-1] for line in output.splitlines() if line.startswith("+ ")]
        self.logger.debug("%s has %d commit(s) of its own against %s.", branch, len(subjects), ref)
        return subjects

    def ticket_of_branch(self, branch: str) -> str:
        """Return the ticket of a ``feature/<ID>`` or ``ticket/<ID>`` branch, or an empty string.

        Args:
            branch (str): The branch.

        Returns:
            str: The ticket ID, or an empty string.
        """
        for prefix in (TicketHomes.BRANCH_PREFIX, TicketHomes.LEGACY_PREFIX):
            if branch.startswith(prefix) and TicketStates.TICKET_PATTERN.match(branch[len(prefix) :]):
                self.logger.debug("%s is the branch of the ticket %s.", branch, branch[len(prefix) :])
                return branch[len(prefix) :]
        self.logger.debug("%s is the branch of no ticket.", branch)
        return ""

    def judge(
        self,
        main: Path,
        ref: str,
        branch: str,
        done: Set[str],
        open_ids: Set[str],
        remote: bool,
        in_use: Optional[str] = None,
    ) -> BranchVerdict:
        """Return the verdict of one branch.

        Args:
            main (Path): The main checkout.
            ref (str): The reference of ``develop``.
            branch (str): The branch, without ``origin/``.
            done (Set[str]): The tickets that are done.
            open_ids (Set[str]): The tickets that are open.
            remote (bool): Whether the branch judged is the one on GitHub.
            in_use (Optional[str]): Why a local worker's branch is still in use (``WorkerUse.reason``), or None.

        Returns:
            BranchVerdict: What to do with the branch.

        Notes:
            - A worker's branch is open only while its worktree is in use (``in_use``); otherwise it is judged like
              any branch, so that ``prune`` removes what finished runs left.
        """
        name = branch
        self.logger.debug("Judging the branch %s.", branch)
        target = f"{TicketGit.REMOTE}/{branch}" if remote else branch
        ticket = self.ticket_of_branch(branch)
        worker = branch.startswith(TicketHomes.WORKTREE_BRANCH_PREFIX)
        if branch in self.PROTECTED:
            return BranchVerdict(name, BranchKind.PROTECTED, self.PROTECTED_REASON[branch], remote)
        if branch == TicketHomes.SHARED_BRANCH and open_ids:
            return BranchVerdict(
                name, BranchKind.OPEN, f"shared by the open tickets {', '.join(sorted(open_ids))}", remote
            )
        if ticket and ticket in open_ids:
            return BranchVerdict(name, BranchKind.OPEN, f"the branch of the open ticket {ticket}", remote)
        if worker and in_use and not remote:
            return BranchVerdict(name, BranchKind.OPEN, in_use, remote)
        if self.git.command(main, "merge-base", "--is-ancestor", target, ref, check=False)[0] == 0:
            return BranchVerdict(name, BranchKind.MERGED, f"merged into {ref}: delete", remote)
        subjects = self.own_commits(main, ref, target)
        if not subjects:
            return BranchVerdict(
                name,
                BranchKind.INTEGRATED,
                f"its changes are already in develop ({ref}) under other commits: delete",
                remote,
            )
        tickets = {match.group(1) for match in map(TicketPublisher.TICKET_SUBJECT.match, subjects) if match}
        every_one_of_a_ticket = len(tickets) > 0 and all(
            TicketPublisher.TICKET_SUBJECT.match(subject) for subject in subjects
        )
        if (worker or ticket) and every_one_of_a_ticket and tickets <= done:
            return BranchVerdict(
                name,
                BranchKind.SUPERSEDED,
                f"{len(subjects)} attempt(s) of the done ticket(s) {', '.join(sorted(tickets))}, replaced in develop: "
                "delete, never rebase",
                remote,
            )
        return BranchVerdict(name, BranchKind.LIVE, f"{len(subjects)} commit(s) of its own: rebase onto {ref}", remote)

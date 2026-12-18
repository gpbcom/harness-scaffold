from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.module.board.branch.enums import (
    BranchAction,
    BranchLocation,
    BranchReason,
    BranchVerdictKind,
)
from hscaffold.model.module.board.branch.verdict.verdict import BranchVerdict
from hscaffold.module.board.branch.repository.repository import BranchRepository
from hscaffold.module.board.branch.ticket.ticket import BranchTicket


class BranchJudge:
    """Give one branch its verdict against the base branch (E-F6-02, BR-F6-04).

    Attributes:
        MERGED_RANK (ClassVar[int]): The rank of a merged reference, the lowest.
        ABANDONED_RANK (ClassVar[int]): The rank of an abandoned reference.
        LIVE_RANK (ClassVar[int]): The rank of a live reference.
        NOT_COMPARABLE_RANK (ClassVar[int]): The rank of a reference that cannot be compared, the highest.
        repository (BranchRepository): The repository the branches are read in.
        config (GitConfig): The Git configuration, which names the protected branches.
        base (str): The branch name judged against, written in the verdict.
        base_reference (str): The reference the branches are compared with.
        tickets (BranchTicket): The reader of tickets in names and subjects.
        logger (Logger): The logger of the judge.

    Notes:
        - **The order of the checks is the safety of the command**: protected, in use, ticket not done, then the
          references. An ancestor never comes before the ticket check, as a new branch of an open ticket has no
          commit yet.
        - With several references, the verdict that keeps the most wins, and a reference that cannot be compared
          wins over the other live ones, so that nothing is rebased blindly.
    """

    MERGED_RANK: ClassVar[int] = 0
    ABANDONED_RANK: ClassVar[int] = 1
    LIVE_RANK: ClassVar[int] = 2
    NOT_COMPARABLE_RANK: ClassVar[int] = 3

    def __init__(
        self,
        repository: BranchRepository,
        config: GitConfig,
        base: str,
        base_reference: str,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the judge.

        Args:
            repository (BranchRepository): The repository the branches are read in.
            config (GitConfig): The Git configuration.
            base (str): The base branch name, written in each verdict.
            base_reference (str): The reference the branches are compared with.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.repository = repository
        self.config = config
        self.base = base
        self.base_reference = base_reference
        self.tickets = BranchTicket()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _protected(self, name: str) -> bool:
        """Tell whether a name is the main or the development branch, ignoring case.

        Args:
            name (str): The branch name.

        Returns:
            bool: ``True`` when the branch is protected.
        """
        protected = {self.config.main_branch.casefold(), self.config.development_branch.casefold()}
        self.logger.debug("Branch %s is checked against %d protected names.", name, len(protected))
        return name.casefold() in protected

    def _rank(self, kind: BranchVerdictKind, reason: BranchReason) -> int:
        """Rank a verdict by how much it keeps.

        Args:
            kind (BranchVerdictKind): The verdict.
            reason (BranchReason): The reason.

        Returns:
            int: The rank, the highest keeping the most.
        """
        self.logger.debug("Ranking %s for %s.", kind.value, reason.value)
        if kind == BranchVerdictKind.LIVE:
            return self.NOT_COMPARABLE_RANK if reason == BranchReason.NOT_COMPARABLE else self.LIVE_RANK
        return self.ABANDONED_RANK if kind == BranchVerdictKind.ABANDONED else self.MERGED_RANK

    def _verdict(
        self,
        name: str,
        location: BranchLocation,
        kind: BranchVerdictKind,
        reason: BranchReason,
        worktree: Optional[Path],
        ticket: Optional[str],
    ) -> BranchVerdict:
        """Build the verdict, its action following its kind.

        Args:
            name (str): The branch name.
            location (BranchLocation): Where the branch exists.
            kind (BranchVerdictKind): The verdict.
            reason (BranchReason): The reason.
            worktree (Optional[Path]): The worktree of the branch, if any.
            ticket (Optional[str]): The ticket of the branch, if any.

        Returns:
            BranchVerdict: The verdict.
        """
        action = BranchAction.NONE
        if kind in (BranchVerdictKind.MERGED, BranchVerdictKind.ABANDONED):
            action = BranchAction.DELETE
        elif kind == BranchVerdictKind.LIVE and reason != BranchReason.NOT_COMPARABLE:
            action = BranchAction.REBASE
        self.logger.debug("Branch %s is %s because %s, action %s.", name, kind.value, reason.value, action.value)
        return BranchVerdict(
            branch=name,
            location=location,
            verdict=kind,
            reason=reason,
            base=self.base,
            worktree=worktree,
            ticket=ticket,
            action=action,
        )

    async def _reference(
        self, reference: str, ticket: Optional[str], done: Set[str]
    ) -> Tuple[BranchVerdictKind, BranchReason]:
        """Judge one reference of the branch against the base reference.

        Args:
            reference (str): The full reference or hash.
            ticket (Optional[str]): The ticket of the branch, if any.
            done (Set[str]): The done tickets.

        Returns:
            Tuple[BranchVerdictKind, BranchReason]: The verdict and its reason.
        """
        self.logger.debug("Judging %s against %s.", reference, self.base_reference)
        if not await self.repository.compared(self.base_reference, reference):
            return BranchVerdictKind.LIVE, BranchReason.NOT_COMPARABLE
        if await self.repository.ancestor(reference, self.base_reference):
            return BranchVerdictKind.MERGED, BranchReason.ANCESTOR
        own = await self.repository.own_subjects(self.base_reference, reference)
        if not own:
            return BranchVerdictKind.MERGED, BranchReason.INTEGRATED
        if ticket is not None and ticket in done and all(self.tickets.of_subject(s) in done for s in own):
            return BranchVerdictKind.ABANDONED, BranchReason.SUPERSEDED
        return BranchVerdictKind.LIVE, BranchReason.OWN_COMMITS

    ############################
    # Publicly Exposed Methods #
    ############################

    async def judge(
        self,
        name: str,
        references: List[str],
        location: BranchLocation,
        done: Set[str],
        in_use: Set[str],
        worktree: Optional[Path] = None,
    ) -> BranchVerdict:
        """Give one branch its verdict.

        Args:
            name (str): The branch name.
            references (List[str]): The full references or hashes of the branch, the local one first.
            location (BranchLocation): Where the branch exists.
            done (Set[str]): The ids of the done tickets.
            in_use (Set[str]): The names of the branches in use.
            worktree (Optional[Path]): The worktree of the branch, if any.

        Returns:
            BranchVerdict: The verdict of the branch.
        """
        ticket = self.tickets.of_branch(name)
        self.logger.debug("Judging branch %s over %d references.", name, len(references))
        if self._protected(name):
            return self._verdict(name, location, BranchVerdictKind.KEEP, BranchReason.PROTECTED, worktree, ticket)
        if name in in_use:
            return self._verdict(name, location, BranchVerdictKind.KEEP, BranchReason.OPEN, worktree, ticket)
        if ticket is not None and ticket not in done:
            return self._verdict(name, location, BranchVerdictKind.KEEP, BranchReason.OPEN, worktree, ticket)
        results: Dict[int, Tuple[BranchVerdictKind, BranchReason]] = {}
        for reference in references:
            kind, reason = await self._reference(reference, ticket, done)
            results.setdefault(self._rank(kind, reason), (kind, reason))
        kind, reason = results[max(results)]
        return self._verdict(name, location, kind, reason, worktree, ticket)

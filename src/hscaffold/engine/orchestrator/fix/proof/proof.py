from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Optional

# First-party imports
from hscaffold.core.git.process.process import GitProcess
from hscaffold.engine.orchestrator.fix.check.check import ClaimCheck
from hscaffold.engine.orchestrator.fix.target.target import ClaimTarget
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.engine.orchestrator.fix.claim.claim import BlockerClaim
from hscaffold.model.engine.orchestrator.fix.proof.enums import ClaimOutcome
from hscaffold.model.engine.orchestrator.fix.proof.proof import ClaimProof


class ClaimProver:
    """Runs a claim's check once on the ticket's tree, then with the blocked task's own change (BR-F5-15).

    Attributes:
        WORKTREE_SUFFIX (ClassVar[str]): What follows the blocked task's id in the name of the throwaway worktree.
        root (Path): The ticket's checkout.
        ticket_id (str): The identifier of the ticket.
        check (ClaimCheck): The check that runs one test target.
        target (ClaimTarget): The mapping of a claim to its test target.
        folder (WorktreeFolder): The folder of the ticket's worktrees.
        git (GitProcess): The runner of Git.
        recorded (Dict[str, ClaimProof]): The proofs already made, by key.
        logger (Logger): The logger of the class.

    Notes:
        - **The throwaway worktree is removed whatever happens** (TKT-27).
        - The output of a check is never logged.
        - The worktree is named after the blocked task, so the claims of one task are proved one after the other.
    """

    WORKTREE_SUFFIX: ClassVar[str] = "-claim"

    def __init__(
        self,
        root: Path,
        ticket_id: str,
        check: ClaimCheck,
        target: ClaimTarget,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the prover of the claims of a ticket.

        Args:
            root (Path): The ticket's checkout.
            ticket_id (str): The identifier of the ticket.
            check (ClaimCheck): The check that runs one test target.
            target (ClaimTarget): The mapping of a claim to its test target.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.root = root
        self.ticket_id = ticket_id
        self.check = check
        self.target = target
        self.folder = WorktreeFolder(root, ticket_id)
        self.git = GitProcess()
        self.recorded: Dict[str, ClaimProof] = {}

    ############################
    # Internal Helpers Methods #
    ############################

    async def _decide(self, claim: BlockerClaim, target: str, patch: Optional[Path], folder: Path) -> ClaimProof:
        """Run the check in a worktree, again with the change when it passes without it.

        Args:
            claim (BlockerClaim): The claim.
            target (str): The one test target.
            patch (Optional[Path]): The pending patch of the blocked task, ``None`` when it has none.
            folder (Path): The worktree, a copy of the ticket's tree.

        Returns:
            ClaimProof: The outcome, with the output of the deciding run.

        Raises:
            SEGitError: If Git is missing, cannot start or times out.
        """
        result = await self.check.result(folder, target)
        failed = ClaimOutcome.PROVED_ON_TREE
        if result.passed is True and patch is not None and patch.is_file() and patch.stat().st_size > 0:
            code, _ = await self.git.probe(["apply", "--binary", str(patch.resolve())], folder)
            if code != 0:
                self.logger.warning("The patch of task %s does not apply, so its claim is unchecked.", claim.task)
                return ClaimProof(claim=claim, outcome=ClaimOutcome.UNCHECKED, target=target, output=result.output)
            self.logger.debug("Running the check of task %s again with its change.", claim.task)
            result = await self.check.result(folder, target)
            failed = ClaimOutcome.PROVED_WITH_CHANGE
        outcome = ClaimOutcome.UNCHECKED
        if result.passed is not None:
            outcome = ClaimOutcome.NOT_PROVED if result.passed else failed
        self.logger.debug("The check of task %s gives %s.", claim.task, outcome.value)
        return ClaimProof(claim=claim, outcome=outcome, target=target, output=result.output)

    async def _run(self, claim: BlockerClaim, target: str, patch: Optional[Path]) -> ClaimProof:
        """Prove a claim in a throwaway worktree, removed afterwards.

        Args:
            claim (BlockerClaim): The claim.
            target (str): The one test target.
            patch (Optional[Path]): The pending patch of the blocked task, ``None`` when it has none.

        Returns:
            ClaimProof: The outcome of the check.

        Raises:
            SEGitError: If the worktree cannot be created.
        """
        worktree = await self.folder.create(f"{claim.task}{self.WORKTREE_SUFFIX}")
        self.logger.debug("Proving a claim of task %s in %s.", claim.task, worktree.path)
        try:
            return await self._decide(claim, target, patch, worktree.path)
        finally:
            await self.folder.remove(worktree)

    ############################
    # Publicly Exposed Methods #
    ############################

    def key(self, claim: BlockerClaim, round_number: int) -> str:
        """Name the proof of a claim in a round.

        Args:
            claim (BlockerClaim): The claim.
            round_number (int): The round of the run.

        Returns:
            str: The round, the task, the file and the target, separated by ``|``.
        """
        return f"{round_number}|{claim.task}|{claim.file}|{self.target.target(claim) or ''}"

    def recorded_proof(self, claim: BlockerClaim, round_number: int) -> Optional[ClaimProof]:
        """Find the proof already made of a claim in a round.

        Args:
            claim (BlockerClaim): The claim.
            round_number (int): The round of the run.

        Returns:
            Optional[ClaimProof]: The recorded proof, ``None`` when there is none.
        """
        return self.recorded.get(self.key(claim, round_number))

    async def prove(self, claim: BlockerClaim, patch: Optional[Path], round_number: int) -> ClaimProof:
        """Prove a claim once in a round.

        Args:
            claim (BlockerClaim): The claim.
            patch (Optional[Path]): The pending patch of the blocked task, ``None`` when it has none.
            round_number (int): The round of the run.

        Returns:
            ClaimProof: The recorded proof of the same claim in this round, else the new one.

        Raises:
            SEGitError: If the worktree cannot be created.
        """
        recorded = self.recorded_proof(claim, round_number)
        if recorded is not None:
            self.logger.debug("The claim of task %s is already proved in round %d.", claim.task, round_number)
            return recorded
        target = self.target.target(claim)
        if target is None:
            proof = ClaimProof(claim=claim, outcome=ClaimOutcome.UNCHECKED)
        else:
            proof = await self._run(claim, target, patch)
        self.recorded[self.key(claim, round_number)] = proof
        self.logger.info(
            "The claim of task %s on %s is %s in round %d.", claim.task, claim.file, proof.outcome.value, round_number
        )
        return proof

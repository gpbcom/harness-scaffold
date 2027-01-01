from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.engine.orchestrator.fix.check.check import ClaimCheck
from hscaffold.engine.orchestrator.fix.claim.claim import ClaimReader
from hscaffold.engine.orchestrator.fix.drift.drift import DevelopmentDrift
from hscaffold.engine.orchestrator.fix.judge.judge import ClaimJudge
from hscaffold.engine.orchestrator.fix.proof.proof import ClaimProver
from hscaffold.engine.orchestrator.fix.target.target import ClaimTarget
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.model.engine.orchestrator.fix.judgement.enums import ClaimDecision
from hscaffold.model.engine.orchestrator.fix.judgement.judgement import ClaimJudgement
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.run.check.check import PackClaimCheck
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.start.rule.area.area import StartArea


class TicketClaims:
    """The proof of the blocker claims of one ticket's run, shared by the waves and the review fix round (BR-F5-15).

    Attributes:
        CLAIM_EVENT (ClassVar[str]): The event of the judgement of a claim.
        root (Path): The ticket's checkout.
        ticket_id (str): The ticket.
        tasks (List[PlanTask]): Every task of the plan.
        integration (TicketIntegration): The integration of the run, which holds the current ownership.
        check (ClaimCheck): The check that runs one test target.
        drift (DevelopmentDrift): What the development branch changed.
        prover (ClaimProver): The prover of the claims, which keeps the proofs of each round.
        handoffs (HandoffFile): The hand-offs of the ticket.
        round_number (int): The round of the run, 0 before the first one.
        areas (Optional[List[str]]): The areas of the ticket, ``None`` until given or first read when judging.
        logger (Logger): The logger of the class.
    """

    CLAIM_EVENT: ClassVar[str] = "{task} claimed {path}: {outcome}, {decision}"

    def __init__(
        self,
        root: Path,
        ticket_id: str,
        tasks: List[PlanTask],
        integration: TicketIntegration,
        load: TicketTestLoad,
        check: Optional[ClaimCheck] = None,
        areas: Optional[Sequence[str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the claims of a ticket's run.

        Args:
            root (Path): The ticket's checkout.
            ticket_id (str): The ticket.
            tasks (List[PlanTask]): Every task of the plan.
            integration (TicketIntegration): The integration of the run.
            load (TicketTestLoad): The loading of tests, whose configuration and language packs are used.
            check (Optional[ClaimCheck]): The check of a claim, the one of the language packs when ``None``.
            areas (Optional[Sequence[str]]): The areas of the ticket, those of its roadmap row when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.root = root
        self.ticket_id = ticket_id
        self.tasks = tasks
        self.integration = integration
        self.check: ClaimCheck = check if check else PackClaimCheck(load.config, load.packs)
        self.drift = DevelopmentDrift(root, load.config.git.development_branch)
        self.prover = ClaimProver(root, ticket_id, self.check, ClaimTarget(tasks, integration.ownership))
        self.handoffs = HandoffFile(root, ticket_id)
        self.round_number = 0
        self.areas: Optional[List[str]] = None if areas is None else list(areas)

    ############################
    # Internal Helpers Methods #
    ############################

    def _ticket_areas(self) -> List[str]:
        """Give the areas of the ticket, reading its roadmap row once when none were given.

        Returns:
            List[str]: The areas, empty when the ticket has none, so that no file lies inside them.
        """
        if self.areas is None:
            self.areas = StartArea(self.root).held(self.ticket_id)
            if self.areas:
                self.logger.debug("The areas of %s are %s.", self.ticket_id, self.areas)
            else:
                self.logger.warning("No area was read for %s, so no unowned file can be given.", self.ticket_id)
        return self.areas

    ############################
    # Publicly Exposed Methods #
    ############################

    def next_round(self) -> int:
        """Start the next round, in which each claim is proved again.

        Returns:
            int: The number of the round.
        """
        self.round_number += 1
        self.logger.debug("Claim round %d of %s starts.", self.round_number, self.ticket_id)
        return self.round_number

    def give(self, judgement: ClaimJudgement) -> None:
        """Give the file of a claim to its new owner when the judgement says so.

        Args:
            judgement (ClaimJudgement): The judgement of the claim.

        Raises:
            SETicketRunConflictUnresolved: When the plan holds no task of the new owner.
            SETicketRunDocumentClaimed: When the new owner would be given a document of the ticket.
        """
        claim = judgement.proof.claim
        if judgement.decision != ClaimDecision.GIVE or judgement.owner is None:
            self.logger.debug("The claim of %s on %s gives no file.", claim.task, claim.file)
            return
        self.integration.give(judgement.owner, claim.file)
        self.logger.info("The claim of %s gave %s to %s.", claim.task, claim.file, judgement.owner)

    async def judge(self, task_id: str, blocked_by: Sequence[str]) -> List[ClaimJudgement]:
        """Judge the claims of a blocked task on the current ownership.

        Args:
            task_id (str): The id of the blocked task.
            blocked_by (Sequence[str]): The blocked-by entries of its hand-off.

        Returns:
            List[ClaimJudgement]: One judgement per claim, in claim order.

        Raises:
            SEGitError: If Git fails to compare the branches or to create the worktree of a proof.
        """
        ownership = self.integration.ownership
        self.prover.target = ClaimTarget(self.tasks, ownership)
        judge = ClaimJudge(self.tasks, ownership, self.prover, self.drift, areas=self._ticket_areas())
        patch = await self.handoffs.patch_path(task_id)
        pending = patch if patch.is_file() else None
        judgements: List[ClaimJudgement] = []
        for claim in ClaimReader(self.tasks, ownership).read(task_id, blocked_by):
            judgement = await judge.judge(claim, pending, self.round_number)
            if judgement.decision != ClaimDecision.NEEDLESS:
                self.integration.progress.add_event(
                    self.CLAIM_EVENT.format(
                        task=task_id,
                        path=claim.file,
                        outcome=judgement.proof.outcome.value,
                        decision=judgement.decision.value,
                    )
                )
            judgements.append(judgement)
        self.logger.info("Judged %d claims of task %s.", len(judgements), task_id)
        return judgements

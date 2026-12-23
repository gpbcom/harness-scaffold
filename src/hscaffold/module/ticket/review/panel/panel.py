from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Dict, List, Optional, Tuple

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.pack.enums import ReviewLens
from hscaffold.model.module.ticket.review.answer.answer import ReviewAnswer
from hscaffold.model.module.ticket.review.enums import ReviewDecision, ReviewMode
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.module.ticket.review.agent.agent import ReviewAgent


class ReviewPanel:
    """The reviewers of a ticket, one per lens, run at once (UC-F5-06, REQ-T06-17).

    Attributes:
        reviewer (ReviewAgent): The reviewer that gives the reviewer of each lens.
        logger (Logger): The logger of the class.

    Notes:
        - **The findings, the prompts and the answers are never logged**, only the lenses, the mode and the counts.
    """

    def __init__(self, reviewer: ReviewAgent, logger: Optional[Logger] = None) -> None:
        """Create the panel.

        Args:
            reviewer (ReviewAgent): The reviewer that gives the reviewer of each lens.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.reviewer = reviewer
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _review(
        self,
        slots: asyncio.Semaphore,
        config: HarnessConfig,
        ticket_id: str,
        mode: ReviewMode,
        diff: str,
        assumptions: List[str],
        lens: ReviewLens,
        findings: List[ReviewFinding],
    ) -> ReviewAnswer:
        """Ask the reviewer of one lens for its verdict, once a slot is free.

        Args:
            slots (asyncio.Semaphore): The slots of the reviewers that run at once.
            config (HarnessConfig): The validated ``harness.yaml``.
            ticket_id (str): The ticket.
            mode (ReviewMode): The mode of the review.
            diff (str): The diff of the ticket's own files.
            assumptions (List[str]): The assumptions of ``PROGRESS.md``.
            lens (ReviewLens): The lens of the reviewer.
            findings (List[ReviewFinding]): The findings the lens receives.

        Returns:
            ReviewAnswer: The answer of the reviewer.

        Raises:
            SETicketReviewNoVerdict: When the reviewer gives no valid verdict.
            SETicketToolMissing: When there is no AI tool to run with.
        """
        async with slots:
            self.logger.debug("Started the %s lens of %s.", lens.value, ticket_id)
            return await self.reviewer.for_lens(lens).review(config, ticket_id, mode, diff, assumptions, findings)

    ############################
    # Publicly Exposed Methods #
    ############################

    def assignments(
        self, lenses: List[ReviewLens], mode: ReviewMode, findings: List[ReviewFinding]
    ) -> List[Tuple[ReviewLens, List[ReviewFinding]]]:
        """Give each lens that runs the findings it receives.

        Args:
            lenses (List[ReviewLens]): The lenses of the review.
            mode (ReviewMode): The mode of the review.
            findings (List[ReviewFinding]): The open findings.

        Returns:
            List[Tuple[ReviewLens, List[ReviewFinding]]]: Each lens that runs with its findings. A full review gives
                every lens every finding, a confirm review gives a lens its own findings only.

        Notes:
            - In a confirm review, a finding that names no known lens goes to the first lens given.
        """
        match mode:
            case ReviewMode.FULL:
                pairs = [(lens, list(findings)) for lens in lenses]
            case ReviewMode.CONFIRM:
                known: Dict[str, ReviewLens] = {lens.value: lens for lens in ReviewLens}
                owned: Dict[ReviewLens, List[ReviewFinding]] = {}
                for finding in findings:
                    lens = known[finding.lens] if finding.lens in known else lenses[0]
                    owned.setdefault(lens, []).append(finding)
                ordered = dict.fromkeys([*lenses, *ReviewLens])
                pairs = [(lens, owned[lens]) for lens in ordered if lens in owned]
        self.logger.debug(
            "Assigned %d findings of a %s review to the lenses %s.",
            len(findings),
            mode.value,
            ", ".join(lens.value for lens, _ in pairs),
        )
        return pairs

    def limit(self, config: HarnessConfig) -> int:
        """Give the most reviewers that run at once (NFR-PERF-07).

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            int: The ``max-agents`` of the ``orchestrator`` section, its default when there is no section.
        """
        orchestrator = config.orchestrator if config.orchestrator else OrchestratorConfig()
        self.logger.debug("At most %d reviewers run at once.", orchestrator.max_agents)
        return orchestrator.max_agents

    async def verdict(
        self,
        config: HarnessConfig,
        ticket_id: str,
        mode: ReviewMode,
        diff: str,
        assumptions: List[str],
        findings: List[ReviewFinding],
        lenses: List[ReviewLens],
    ) -> ReviewAnswer:
        """Run the reviewer of each lens at once and merge their findings.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            ticket_id (str): The ticket.
            mode (ReviewMode): The mode of the review.
            diff (str): The diff of the ticket's own files.
            assumptions (List[str]): The assumptions of ``PROGRESS.md``.
            findings (List[ReviewFinding]): The open blocking findings, for a confirm review.
            lenses (List[ReviewLens]): The lenses of the review.

        Returns:
            ReviewAnswer: Every finding of every lens, each naming its lens, asking for changes when one is blocking.

        Raises:
            SETicketReviewNoVerdict: When the reviewer of a lens gives no valid verdict.
            SETicketToolMissing: When there is no AI tool to run with.

        Notes:
            - Every lens finishes before the error of the first failing one, in assignment order, is raised.
        """
        pairs = self.assignments(lenses, mode, findings)
        slots = asyncio.Semaphore(self.limit(config))
        outcomes = await asyncio.gather(
            *(self._review(slots, config, ticket_id, mode, diff, assumptions, lens, own) for lens, own in pairs),
            return_exceptions=True,
        )
        merged: List[ReviewFinding] = []
        for (lens, _), outcome in zip(pairs, outcomes, strict=True):
            if isinstance(outcome, BaseException):
                self.logger.error(
                    "The %s lens of the %s review of %s failed with %s.",
                    lens.value,
                    mode.value,
                    ticket_id,
                    type(outcome).__name__,
                )
                raise outcome
            merged.extend(finding.model_copy(update={"lens": lens.value}) for finding in outcome.findings)
        blocking = any(finding.blocking for finding in merged)
        self.logger.info(
            "The %s review of %s through %d lenses gave %d findings.", mode.value, ticket_id, len(pairs), len(merged)
        )
        return ReviewAnswer(verdict=ReviewDecision.CHANGES if blocking else ReviewDecision.APPROVE, findings=merged)

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.ticket.review.answer.answer import ReviewAnswer
from hscaffold.model.module.ticket.review.answer.exception import SEInvalidReviewAnswerException
from hscaffold.model.module.ticket.review.enums import ReviewMode
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.module.ticket.agent.agent import TicketAgent
from hscaffold.module.ticket.exception import SETicketAgentAnswerInvalid
from hscaffold.module.ticket.review.exception import SETicketReviewNoVerdict


class ReviewAgent:
    """The call of the reviewer agent, with its prompts (UC-F5-06).

    Attributes:
        TEMPLATE_OWNER (ClassVar[Tuple[str, ...]]): The folders of the templates below ``conf/templates``.
        FULL_FILE (ClassVar[str]): The template of a full review.
        CONFIRM_FILE (ClassVar[str]): The template of a confirm review.
        ATTEMPTS_MAX (ClassVar[int]): The most times the reviewer is asked for one verdict.
        NONE (ClassVar[str]): The text of an empty list.
        root (Path): The project root.
        agent (TicketAgent): The call that runs the agent.
        logger (Logger): The logger of the class.

    Notes:
        - **The prompt and the answer are never logged**, only the ticket, the mode and the counts.
    """

    TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("ticket", "review")
    FULL_FILE: ClassVar[str] = "full.md"
    CONFIRM_FILE: ClassVar[str] = "confirm.md"
    ATTEMPTS_MAX: ClassVar[int] = 2
    NONE: ClassVar[str] = "None."

    def __init__(self, root: Path, agent: Optional[TicketAgent] = None, logger: Optional[Logger] = None) -> None:
        """Create the reviewer call.

        Args:
            root (Path): The project root.
            agent (Optional[TicketAgent]): The agent call, ``TicketAgent(root)`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.agent = agent if agent else TicketAgent(root)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _template(self, mode: ReviewMode) -> Path:
        """Find the template of a review mode.

        Args:
            mode (ReviewMode): The mode of the review.

        Returns:
            Path: The absolute path of the template.
        """
        file = self.CONFIRM_FILE if mode == ReviewMode.CONFIRM else self.FULL_FILE
        self.logger.debug("Chose the %s template.", file)
        return AppConfigFile().templates(*self.TEMPLATE_OWNER) / file

    ############################
    # Publicly Exposed Methods #
    ############################

    def values(
        self,
        ticket_id: str,
        diff: str,
        assumptions: List[str],
        findings: List[ReviewFinding],
    ) -> Dict[str, str]:
        """Write the value of each placeholder of the templates.

        Args:
            ticket_id (str): The ticket.
            diff (str): The diff of the ticket's own files.
            assumptions (List[str]): The assumptions of ``PROGRESS.md``.
            findings (List[ReviewFinding]): The findings to list.

        Returns:
            Dict[str, str]: The value of each placeholder.
        """
        listed = [f"- {finding.file}: {finding.text}" if finding.file else f"- {finding.text}" for finding in findings]
        self.logger.debug("Wrote the values of the review of %s.", ticket_id)
        return {
            "ticket": ticket_id,
            "ticket-file": f"docs/tickets/{ticket_id}/TICKET.md",
            "diff": diff,
            "assumptions": "\n".join(f"- {text}" for text in assumptions) if assumptions else self.NONE,
            "findings": "\n".join(listed) if listed else self.NONE,
        }

    async def review(
        self,
        config: HarnessConfig,
        ticket_id: str,
        mode: ReviewMode,
        diff: str,
        assumptions: List[str],
        findings: List[ReviewFinding],
    ) -> ReviewAnswer:
        """Ask the reviewer for a verdict, once more when the answer is refused.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            ticket_id (str): The ticket.
            mode (ReviewMode): The mode of the review.
            diff (str): The diff of the ticket's own files.
            assumptions (List[str]): The assumptions of ``PROGRESS.md``.
            findings (List[ReviewFinding]): The open blocking findings, for a confirm review.

        Returns:
            ReviewAnswer: The verdict and its findings.

        Raises:
            SETicketReviewNoVerdict: When no attempt gives a valid verdict.
            SETicketToolMissing: When there is no AI tool to run with.
        """
        values = self.values(ticket_id, diff, assumptions, findings)
        template = self._template(mode)
        for attempt in range(1, self.ATTEMPTS_MAX + 1):
            try:
                result = await self.agent.ask(config, AgentKind.REVIEWER, ticket_id, template, values)
                answer = ReviewAnswer.model_validate(result)
            except (SEInvalidReviewAnswerException, ValidationError, SETicketAgentAnswerInvalid) as error:
                self.logger.warning(
                    "The %s review of %s gave no valid verdict, attempt %d of %d: %s.",
                    mode.value,
                    ticket_id,
                    attempt,
                    self.ATTEMPTS_MAX,
                    type(error).__name__,
                )
                continue
            self.logger.info(
                "The %s review of %s gave %d blocking and %d follow-up findings.",
                mode.value,
                ticket_id,
                len(answer.blocking),
                len(answer.follow_ups),
            )
            return answer
        self.logger.error("The %s review of %s gave no valid verdict.", mode.value, ticket_id)
        raise SETicketReviewNoVerdict(
            f"The reviewer of {ticket_id} gave no valid verdict in {self.ATTEMPTS_MAX} attempts.",
            "Run the review again.",
        )

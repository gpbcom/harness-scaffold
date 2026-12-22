from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Tuple, Union

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.ticket.review.answer.answer import ReviewAnswer
from hscaffold.model.module.ticket.review.enums import ReviewMode
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.module.ticket.review.agent.agent import ReviewAgent
from hscaffold.module.ticket.review.exception import SETicketReviewError


class StandInReviewAgent(ReviewAgent):
    """A reviewer that answers the scripted answers in turn and keeps what it was asked.

    Attributes:
        answers (List[Union[ReviewAnswer, SETicketReviewError]]): What is left to give.
        calls (List[Tuple[ReviewMode, List[ReviewFinding]]]): The mode and the findings of each call, in order.
        logger (Logger): Logger instance.
    """

    def __init__(
        self, root: Path, answers: List[Union[ReviewAnswer, SETicketReviewError]], logger: Optional[Logger] = None
    ) -> None:
        super().__init__(root)
        self.logger = logger if logger else getLogger(__name__)
        self.answers = list(answers)
        self.calls: List[Tuple[ReviewMode, List[ReviewFinding]]] = []

    async def review(
        self,
        config: HarnessConfig,
        ticket_id: str,
        mode: ReviewMode,
        diff: str,
        assumptions: List[str],
        findings: List[ReviewFinding],
    ) -> ReviewAnswer:
        self.calls.append((mode, list(findings)))
        answer = self.answers.pop(0)
        if isinstance(answer, SETicketReviewError):
            raise answer
        return answer

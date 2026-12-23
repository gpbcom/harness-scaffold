from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List, Mapping, Optional, Sequence, Tuple, Union

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.pack.enums import ReviewLens
from hscaffold.model.module.ticket.review.answer.answer import ReviewAnswer
from hscaffold.model.module.ticket.review.enums import ReviewMode
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.module.ticket.review.agent.agent import ReviewAgent
from hscaffold.module.ticket.review.exception import SETicketReviewError


class StandInLensAgent(ReviewAgent):
    """A reviewer that answers the scripted answers of its lens in turn and records what it and its siblings did.

    Attributes:
        script (Dict[ReviewLens, List[Union[ReviewAnswer, SETicketReviewError]]]): What each lens has left to give,
            read from the reviewer that holds the record.
        record (StandInLensAgent): The reviewer that holds the record shared by the siblings.
        calls (List[Tuple[ReviewLens, ReviewMode, List[ReviewFinding]]]): Each call, in the order it started.
        running (int): The reviewers under way.
        peak (int): The most reviewers under way at once.
    """

    def __init__(
        self,
        root: Path,
        script: Mapping[ReviewLens, Sequence[Union[ReviewAnswer, SETicketReviewError]]],
        lens: ReviewLens = ReviewLens.SPECIFICATIONS,
        shared: Optional[StandInLensAgent] = None,
    ) -> None:
        super().__init__(root, None, lens)
        self.script: Dict[ReviewLens, List[Union[ReviewAnswer, SETicketReviewError]]] = {
            name: list(answers) for name, answers in script.items()
        }
        self.record: StandInLensAgent = shared if shared else self
        self.calls: List[Tuple[ReviewLens, ReviewMode, List[ReviewFinding]]] = []
        self.running = 0
        self.peak = 0

    def for_lens(self, lens: ReviewLens) -> StandInLensAgent:
        return StandInLensAgent(self.root, self.script, lens, self.record)

    async def review(
        self,
        config: HarnessConfig,
        ticket_id: str,
        mode: ReviewMode,
        diff: str,
        assumptions: List[str],
        findings: List[ReviewFinding],
    ) -> ReviewAnswer:
        record = self.record
        record.calls.append((self.lens, mode, list(findings)))
        record.running += 1
        record.peak = max(record.peak, record.running)
        await asyncio.sleep(0.02)
        record.running -= 1
        answer = record.script[self.lens].pop(0)
        if isinstance(answer, SETicketReviewError):
            raise answer
        return answer

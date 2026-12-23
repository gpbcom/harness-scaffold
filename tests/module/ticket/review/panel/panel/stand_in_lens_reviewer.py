from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List, Mapping, Optional, Tuple, Union

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.pack.enums import ReviewLens
from hscaffold.model.module.ticket.review.answer.answer import ReviewAnswer
from hscaffold.model.module.ticket.review.enums import ReviewMode
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.module.ticket.review.agent.agent import ReviewAgent
from hscaffold.module.ticket.review.exception import SETicketReviewError


class StandInLensReviewer(ReviewAgent):
    """A reviewer that answers the scripted entry of its lens and records what it and its siblings were asked.

    Attributes:
        script (Mapping[ReviewLens, Union[ReviewAnswer, SETicketReviewError]]): What each lens answers or raises.
        record (StandInLensReviewer): The reviewer that holds the record shared by the siblings.
        calls (List[Tuple[ReviewLens, ReviewMode, List[ReviewFinding]]]): Each call, in the order it started.
        finished (List[ReviewLens]): The lens of each call that ran to its end.
        delays_s (Dict[ReviewLens, float]): How long a lens takes, 0.02 for a lens not listed.
        running (int): The calls under way.
        peak (int): The most calls under way at once.
    """

    def __init__(
        self,
        root: Path,
        script: Mapping[ReviewLens, Union[ReviewAnswer, SETicketReviewError]],
        lens: ReviewLens = ReviewLens.SPECIFICATIONS,
        shared: Optional[StandInLensReviewer] = None,
    ) -> None:
        super().__init__(root, None, lens)
        self.script = script
        self.record: StandInLensReviewer = shared if shared else self
        self.calls: List[Tuple[ReviewLens, ReviewMode, List[ReviewFinding]]] = []
        self.finished: List[ReviewLens] = []
        self.delays_s: Dict[ReviewLens, float] = {}
        self.running = 0
        self.peak = 0

    def for_lens(self, lens: ReviewLens) -> StandInLensReviewer:
        return StandInLensReviewer(self.root, self.script, lens, self.record)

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
        await asyncio.sleep(record.delays_s.get(self.lens, 0.02))
        record.running -= 1
        record.finished.append(self.lens)
        answer = self.script[self.lens]
        if isinstance(answer, SETicketReviewError):
            raise answer
        return answer

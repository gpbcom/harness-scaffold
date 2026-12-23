from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Mapping, Optional, Sequence, Tuple, Union

# First-party imports
from hscaffold.model.engine.orchestrator.pack.enums import ReviewLens
from hscaffold.model.module.ticket.review.answer.answer import ReviewAnswer
from hscaffold.model.module.ticket.review.enums import FindingSeverity, ReviewMode
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.module.ticket.review.choice.choice import ReviewLensChoice
from hscaffold.module.ticket.review.exception import SETicketReviewError
from hscaffold.module.ticket.review.review import TicketReview
from tests.module.ticket.review.review.helpers import OWN_FILES, StandInFixer
from tests.module.ticket.review.review.lensed.choice.stand_in_lens_choice import StandInLensChoice
from tests.module.ticket.review.review.lensed.stand_in_lens_agent import StandInLensAgent
from tests.module.ticket.run.helpers import TICKET

THREE_LENSES = [ReviewLens.SPECIFICATIONS, ReviewLens.TESTS, ReviewLens.SECURITY]

LensCall = Tuple[ReviewLens, ReviewMode, List[ReviewFinding]]


def a_lens_finding(lens: ReviewLens, text: str, blocking: bool = True) -> ReviewFinding:
    """Build one finding of a lens, blocking or a follow-up."""
    severity = FindingSeverity.BLOCKING if blocking else FindingSeverity.FOLLOW_UP
    return ReviewFinding(lens=lens.value, severity=severity, text=text)


def a_lensed_review(
    root: Path,
    lenses: Union[List[ReviewLens], ReviewLensChoice],
    script: Mapping[ReviewLens, Sequence[Union[ReviewAnswer, SETicketReviewError]]],
    fixer: Optional[StandInFixer] = None,
) -> Tuple[TicketReview, StandInLensAgent, StandInFixer]:
    """Build the review with its stand-in reviewers and fixer, over fixed lenses or a given choice."""
    agent = StandInLensAgent(root, script)
    stand_in = fixer if fixer else StandInFixer()
    choice = lenses if isinstance(lenses, ReviewLensChoice) else StandInLensChoice(lenses)
    review = TicketReview(root, TICKET, list(OWN_FILES), stand_in.fix, agent=agent, lenses=choice)
    return review, agent, stand_in


def in_lens_order(calls: List[LensCall]) -> List[LensCall]:
    """Sort the calls of one round by the order of the lenses, as they run at once."""
    return sorted(calls, key=lambda call: list(ReviewLens).index(call[0]))

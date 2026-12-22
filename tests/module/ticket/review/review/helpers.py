from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional, Sequence, Tuple, Union

# First-party imports
from hscaffold.model.module.ticket.review.answer.answer import ReviewAnswer
from hscaffold.model.module.ticket.review.enums import FindingSeverity, ReviewDecision
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.review.exception import SETicketReviewError
from hscaffold.module.ticket.review.record.record import ReviewRecordFile
from hscaffold.module.ticket.review.review import TicketReview
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.review.review.stand_in_agent import StandInReviewAgent
from tests.module.ticket.run.helpers import TICKET, a_task, write_approved_plan

OWN_FILES = ["src/app.py"]


class StandInFixer:
    """A fixer that records each call and answers the ids of the findings it was given."""

    def __init__(self) -> None:
        self.calls: List[List[ReviewFinding]] = []

    async def fix(self, findings: List[ReviewFinding]) -> List[str]:
        self.calls.append(list(findings))
        return [finding.text for finding in findings]


def a_repository(folder: Path) -> Path:
    """Build a sample repository with ``harness.yaml``, an approved plan and the progress file of the ticket."""
    root = SampleRepository().create(folder)
    write_approved_plan(root, [a_task("K01")])
    TicketProgressFile(ticket_folder(root)).create()
    return root


def ticket_folder(root: Path) -> Path:
    """Give the folder of the ticket under ``root``."""
    return root / "docs" / "tickets" / TICKET


def a_finding(text: str, blocking: bool = True) -> ReviewFinding:
    """Build one finding, blocking or a follow-up."""
    severity = FindingSeverity.BLOCKING if blocking else FindingSeverity.FOLLOW_UP
    return ReviewFinding(severity=severity, text=text)


def changes(*findings: ReviewFinding) -> ReviewAnswer:
    """Build the answer of a reviewer that asks for changes."""
    return ReviewAnswer(verdict=ReviewDecision.CHANGES, findings=list(findings))


def approval(*findings: ReviewFinding) -> ReviewAnswer:
    """Build the answer of a reviewer that approves, with follow-ups only."""
    return ReviewAnswer(verdict=ReviewDecision.APPROVE, findings=list(findings))


def a_review(
    root: Path,
    answers: Sequence[Union[ReviewAnswer, SETicketReviewError]],
    fixer: Optional[StandInFixer] = None,
) -> Tuple[TicketReview, StandInReviewAgent, StandInFixer]:
    """Build the review with its stand-in reviewer and fixer."""
    agent = StandInReviewAgent(root, list(answers))
    stand_in = fixer if fixer else StandInFixer()
    review = TicketReview(root, TICKET, list(OWN_FILES), stand_in.fix, agent=agent)
    return review, agent, stand_in


def record_file(root: Path) -> ReviewRecordFile:
    """Give the record file of the ticket under ``root``."""
    return ReviewRecordFile(ticket_folder(root))

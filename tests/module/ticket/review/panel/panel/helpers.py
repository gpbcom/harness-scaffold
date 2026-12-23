from __future__ import annotations

# Standard library imports
import asyncio
from typing import List, Optional

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.pack.enums import ReviewLens
from hscaffold.model.module.ticket.review.answer.answer import ReviewAnswer
from hscaffold.model.module.ticket.review.enums import FindingSeverity, ReviewDecision, ReviewMode
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.module.ticket.review.panel.panel import ReviewPanel
from tests.module.ticket.review.panel.panel.stand_in_lens_reviewer import StandInLensReviewer
from tests.module.ticket.run.helpers import a_config

THREE_LENSES = [ReviewLens.SPECIFICATIONS, ReviewLens.TESTS, ReviewLens.SECURITY]


def a_limited_config(max_agents: Optional[int] = None) -> HarnessConfig:
    """Build a configuration with the orchestrator section of ``max_agents``, or none."""
    section = None if max_agents is None else OrchestratorConfig.model_validate({"max-agents": max_agents})
    return a_config().model_copy(update={"orchestrator": section})


def a_finding(lens: str, text: str, blocking: bool = True) -> ReviewFinding:
    """Build one finding of a lens, blocking or a follow-up."""
    severity = FindingSeverity.BLOCKING if blocking else FindingSeverity.FOLLOW_UP
    return ReviewFinding(lens=lens, severity=severity, text=text)


def an_answer(*findings: ReviewFinding) -> ReviewAnswer:
    """Build the answer of a reviewer, asking for changes when a finding is blocking."""
    blocking = any(finding.blocking for finding in findings)
    decision = ReviewDecision.CHANGES if blocking else ReviewDecision.APPROVE
    return ReviewAnswer(verdict=decision, findings=list(findings))


def give_verdict(
    reviewer: StandInLensReviewer,
    mode: ReviewMode = ReviewMode.FULL,
    findings: Optional[List[ReviewFinding]] = None,
    lenses: Optional[List[ReviewLens]] = None,
    max_agents: Optional[int] = None,
) -> ReviewAnswer:
    """Run the verdict of a panel over ``reviewer``."""
    return asyncio.run(
        ReviewPanel(reviewer).verdict(
            a_limited_config(max_agents),
            "T9.01",
            mode,
            "DIFF-MARKER",
            ["ASSUMPTION-MARKER"],
            list(findings) if findings else [],
            list(lenses) if lenses else list(THREE_LENSES),
        )
    )

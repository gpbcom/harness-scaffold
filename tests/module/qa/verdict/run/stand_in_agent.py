from __future__ import annotations

from pathlib import Path
from typing import List, Mapping, Optional, Sequence

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.qa.judge.answer.answer import TriageAnswer
from hscaffold.model.module.qa.judge.candidate.candidate import TriageCandidate
from hscaffold.module.qa.verdict.exception import SEVerdictTriageInvalid
from hscaffold.module.qa.verdict.triage.agent.agent import TriageAgent


class CannedTriageAgent(TriageAgent):
    """A triage agent that answers from canned answers and records every candidate, so that no AI tool runs."""

    def __init__(self, folder: Path, answers: Mapping[str, TriageAnswer]) -> None:
        super().__init__(folder)
        self.answers = dict(answers)
        self.asked: List[str] = []

    async def ask(
        self, config: HarnessConfig, candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None
    ) -> TriageAnswer:
        self.asked.append(candidate.id)
        if candidate.id not in self.answers:
            raise SEVerdictTriageInvalid("The agent gave no usable answer.", "Run the judging again.")
        return self.answers[candidate.id]

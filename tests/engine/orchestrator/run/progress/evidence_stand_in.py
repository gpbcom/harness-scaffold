from __future__ import annotations

# Standard library imports
from typing import Optional

# First-party imports
from hscaffold.engine.orchestrator.run.progress.exception import SEProgressSourceError
from hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence import RunEvidence
from hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot import RunSnapshot
from tests.engine.orchestrator.run.progress.source_stand_in import ProgressSourceStandIn


class EvidenceSourceStandIn(ProgressSourceStandIn):
    def __init__(
        self,
        snapshot: Optional[RunSnapshot] = None,
        evidence: Optional[RunEvidence] = None,
        fail_evidence: bool = False,
    ) -> None:
        super().__init__(snapshot)
        self.run_evidence = evidence
        self.fail_evidence = fail_evidence

    def evidence(self) -> Optional[RunEvidence]:
        if self.fail_evidence:
            raise SEProgressSourceError("The journal cannot be read.", "Check the run folder.")
        return self.run_evidence

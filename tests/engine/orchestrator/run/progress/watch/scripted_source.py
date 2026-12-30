from __future__ import annotations

from pathlib import Path
from typing import List, Optional, Sequence, Union

from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.run.progress.exception import SEProgressSourceError
from hscaffold.engine.orchestrator.run.progress.source.journal.journal import JournalProgressSource
from hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence import RunEvidence
from hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot import RunSnapshot
from hscaffold.model.engine.orchestrator.run.progress.run.status.enums import RunWatchState
from hscaffold.model.engine.orchestrator.run.progress.run.status.status import RunStatus


class ScriptedSource(JournalProgressSource):
    """A journal source whose status follows a script, its last step repeating."""

    def __init__(
        self,
        root: Path,
        ticket: str,
        script: Sequence[Union[RunWatchState, SEProgressSourceError]],
        silent_s: Optional[float] = None,
    ) -> None:
        super().__init__(JournalRecorder(root / ".git", ticket), f"Scripted {ticket}", [], [])
        self.script = list(script)
        self.silent_s = silent_s
        self.merged_seen: List[bool] = []

    def status(self) -> RunStatus:
        step = self.script[min(len(self.merged_seen), len(self.script) - 1)]
        self.merged_seen.append(self.merged)
        if isinstance(step, SEProgressSourceError):
            raise step
        return RunStatus(ticket_id=self.recorder.ticket, state=step, silent_s=self.silent_s)

    def read(self) -> RunSnapshot:
        return RunSnapshot(ticket_id=self.recorder.ticket, title=self.title, wave=1, waves=1)

    def evidence(self) -> RunEvidence:
        return RunEvidence(live=True)

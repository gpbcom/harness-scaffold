from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Sequence

# First-party imports
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.module.qa.persona.fake.adapter import StandInPersonaAdapter


class SnapshotAdapter(StandInPersonaAdapter):
    """The stand-in adapter that also lists the files of the working folder of each run, before the run starts."""

    def __init__(self, answers: Sequence[str], folder: Path) -> None:
        super().__init__(answers, folder)
        self.snapshots: List[List[str]] = []

    def headless_command(self, request: AgentRequest) -> HeadlessCommand:
        """Record the files below the working folder, then build the command as the stand-in does."""
        folder = Path(request.worktree)
        self.snapshots.append(
            sorted(path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file())
        )
        return super().headless_command(request)

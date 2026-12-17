from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional

from hscaffold.model.module.setup.step.enums import SetupStepState
from hscaffold.model.module.setup.step.step import SetupStep
from hscaffold.module.setup.generation.sequence.state.state import SetupStateFile
from tests.module.setup.scripted_runner import ScriptedStepRunner


class StateReadingRunner(ScriptedStepRunner):
    def __init__(self, root: Path) -> None:
        super().__init__()
        self.root = root
        self.seen: Dict[str, SetupStepState] = {}

    def perform(self, step: SetupStep, project_root: Path) -> Optional[str]:
        state = SetupStateFile().read(self.root)
        assert state is not None
        current = state.step(step.id)
        assert current is not None
        self.seen[step.id] = current.state
        return super().perform(step, project_root)

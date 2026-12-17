from __future__ import annotations

from pathlib import Path
from typing import Callable, Optional

from hscaffold.model.module.setup.step.step import SetupStep
from hscaffold.module.setup.generation.step.run.run import StepRun


class ScriptedStepRun(StepRun):
    """A real run of one step that hands its work to a function, as the scripted factory gives it."""

    def __init__(
        self, perform: Callable[[SetupStep, Path], Optional[str]], step: SetupStep, project_root: Path
    ) -> None:
        super().__init__(step, project_root)
        self.perform = perform

    async def _perform(self) -> Optional[str]:
        return self.perform(self.step, self.project_root)

from __future__ import annotations

from pathlib import Path
from typing import Optional

from hscaffold.model.setup.step.step import SetupStep
from hscaffold.module.setup.generation.step.runner.runner import SetupStepRunner


class StandInRunner(SetupStepRunner):
    """A real runner that does no work, to build the state of a setup that stopped."""

    def perform(self, step: SetupStep, project_root: Path) -> Optional[str]:
        return None

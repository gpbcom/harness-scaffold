from __future__ import annotations

from pathlib import Path
from typing import Optional

from hscaffold.models.setup.steps.step import SetupStep
from hscaffold.modules.setup.step_runners.step_runner import SetupStepRunner


class StandInRunner(SetupStepRunner):
    """A real runner that does no work, to build the state of a setup that stopped."""

    def perform(self, step: SetupStep, project_root: Path) -> Optional[str]:
        return None

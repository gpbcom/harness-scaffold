from __future__ import annotations

from typing import ClassVar

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.step.step import AdoptStep


class StoppingStep(AdoptStep):
    """A stand-in step that fails: it sets its exit code to ``FAILURE``."""

    STAGE: ClassVar[AdoptStage] = AdoptStage.LINTER

    async def perform(self) -> None:
        """Set the exit code to ``FAILURE``."""
        self.exit_code = ExitCode.FAILURE

from __future__ import annotations

from typing import ClassVar, List

from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.step.step import AdoptStep


class FollowingStep(AdoptStep):
    """A stand-in step that comes after the scan and notes that it ran."""

    STAGE: ClassVar[AdoptStage] = AdoptStage.INSTRUCTION
    RUNS: ClassVar[List[str]] = []

    async def perform(self) -> None:
        """Note that the step ran."""
        FollowingStep.RUNS.append(str(self.state.root))

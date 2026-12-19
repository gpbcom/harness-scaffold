from __future__ import annotations

from typing import ClassVar

from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.step.step import AdoptStep


class RecordingStep(AdoptStep):
    STAGE: ClassVar[AdoptStage] = AdoptStage.INSTRUCTION
    performed_count: int = 0

    async def perform(self) -> None:
        self.performed_count += 1

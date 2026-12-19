from __future__ import annotations

from typing import ClassVar

from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.step.step import AdoptStep


class FoundStep(AdoptStep):
    """A step for the stage ``INSTRUCTION``, in the module the registry looks in, which does nothing."""

    STAGE: ClassVar[AdoptStage] = AdoptStage.INSTRUCTION

    ############################
    # Publicly Exposed Methods #
    ############################

    async def perform(self) -> None:
        return None

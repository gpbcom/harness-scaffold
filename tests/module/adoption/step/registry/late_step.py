from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.step.step import AdoptStep


class LateStep(AdoptStep):
    """A real step for the stage ``INSTRUCTION``, which does nothing."""

    STAGE: ClassVar[AdoptStage] = AdoptStage.INSTRUCTION

    ############################
    # Publicly Exposed Methods #
    ############################

    async def perform(self) -> None:
        return None

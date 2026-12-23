from __future__ import annotations

# Standard library imports
from typing import List, Optional

# First-party imports
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.pack.enums import ReviewLens
from hscaffold.module.ticket.review.choice.choice import ReviewLensChoice


class StandInLensChoice(ReviewLensChoice):
    """A choice that gives the lenses it was built with, whatever the workflow pack says.

    Attributes:
        fixed (List[ReviewLens]): The lenses given.
    """

    def __init__(self, lenses: List[ReviewLens]) -> None:
        super().__init__()
        self.fixed = list(lenses)

    def lenses(self, orchestrator: Optional[OrchestratorConfig]) -> List[ReviewLens]:
        return list(self.fixed)

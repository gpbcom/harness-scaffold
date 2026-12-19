from __future__ import annotations

from typing import List, Sequence

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.ci.step.step import CiStep
from tests.module.setup.init.summary.stand_in_pack import StandInPack


class StepPack(StandInPack):
    """A stand-in pack whose ``ci_steps`` returns the steps it is given."""

    def __init__(self, pack_id: str, steps: Sequence[CiStep]) -> None:
        super().__init__(pack_id, ["default"], [])
        self.steps = list(steps)

    def ci_steps(self, config: HarnessConfig) -> List[CiStep]:
        return list(self.steps)

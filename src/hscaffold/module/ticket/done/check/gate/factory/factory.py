from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional, Sequence

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.engine.orchestrator.run.scratch.scratch import ScratchFolder
from hscaffold.model.module.ticket.done.step.step import DoneStep
from hscaffold.module.ticket.done.check.evidence.evidence import EvidenceFile
from hscaffold.module.ticket.done.check.gate.gate import DoneGate
from hscaffold.module.ticket.done.check.lock.lock import EndToEndLock
from hscaffold.module.ticket.done.check.slot.slot import HeavySlot


class DoneGateFactory(RunnableFactory[DoneGate]):
    """Factory that builds a done gate.

    Attributes:
        steps (List[DoneStep]): The steps to run, in order.
        tree (Path): The tree the steps run on.
        evidence (EvidenceFile): The writer of the evidence files.
        slot (HeavySlot): The heavy-work slot.
        timeout_s (int): The time one command may take, in seconds.
        lock (Optional[EndToEndLock]): The end-to-end lock, ``None`` for the gate's default one.
        scratch (Optional[ScratchFolder]): The folder of the commands' temporary files, ``None`` for none.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        steps: Sequence[DoneStep],
        tree: Path,
        evidence: EvidenceFile,
        slot: HeavySlot,
        timeout_s: int = 1800,
        lock: Optional[EndToEndLock] = None,
        scratch: Optional[ScratchFolder] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            steps (Sequence[DoneStep]): The steps to run, in order.
            tree (Path): The tree the steps run on.
            evidence (EvidenceFile): The writer of the evidence files.
            slot (HeavySlot): The heavy-work slot.
            timeout_s (int): The time one command may take, in seconds.
            lock (Optional[EndToEndLock]): The end-to-end lock, the gate's default one when ``None``.
            scratch (Optional[ScratchFolder]): The folder of the commands' temporary files, none when ``None``.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.steps = list(steps)
        self.tree = tree
        self.evidence = evidence
        self.slot = slot
        self.timeout_s = timeout_s
        self.lock = lock
        self.scratch = scratch
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> DoneGate:
        """Build a new gate.

        Returns:
            DoneGate: A new gate, not yet initialised.
        """
        self.logger.debug("Creating a done gate for %d steps.", len(self.steps))
        return DoneGate(
            self.steps, self.tree, self.evidence, self.slot, self.timeout_s, lock=self.lock, scratch=self.scratch
        )

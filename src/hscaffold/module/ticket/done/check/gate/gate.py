from __future__ import annotations

# Standard library imports
import asyncio
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Set

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.engine.orchestrator.run.command.exception import SEFixedCommandUnstartable
from hscaffold.engine.orchestrator.run.command.factory.factory import FixedCommandFactory
from hscaffold.engine.orchestrator.run.scratch.scratch import ScratchFolder
from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.model.module.ticket.done.step.step import DoneStep
from hscaffold.model.module.ticket.done.verdict.verdict import DoneVerdict
from hscaffold.module.ticket.done.check.evidence.evidence import EvidenceFile
from hscaffold.module.ticket.done.check.lock.lock import EndToEndLock
from hscaffold.module.ticket.done.check.output.output import ToolOutput
from hscaffold.module.ticket.done.check.slot.slot import HeavySlot
from hscaffold.module.ticket.exception import SETicketToolMissing


class DoneGate(AsyncRunnable):
    """Runs the checks of a ticket as fixed commands, one after the other, their exit codes deciding.

    Attributes:
        TIMEOUT_S (ClassVar[int]): The time one command may take, in seconds, by default.
        INSTALL (ClassVar[str]): The name of the step whose failure makes the other steps of its pack not applicable.
        steps (List[DoneStep]): The steps to run, in order.
        tree (Path): The tree the steps run on.
        evidence (EvidenceFile): The writer of the evidence files.
        slot (HeavySlot): The heavy-work slot, taken when a step is heavy.
        timeout_s (int): The time one command may take, in seconds.
        lock (EndToEndLock): The end-to-end lock of the repository, taken around an end-to-end step.
        scratch (Optional[ScratchFolder]): The folder of the commands' temporary files, ``None`` for the system's.
        verdicts (List[DoneVerdict]): One verdict per step, empty until ``run``.
        logger (Logger): The logger of the gate.

    Notes:
        - No agent is called: the exit code of each command is the verdict (REQ-T06-03).
        - A failed step never stops the next ones.
        - **No output is logged**: it goes to the evidence file only.
        - **The end-to-end lock is only held around an end-to-end step**, always after the heavy slot.
    """

    TIMEOUT_S: ClassVar[int] = 1800
    INSTALL: ClassVar[str] = "install"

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
        """Create the gate, running nothing.

        Args:
            steps (Sequence[DoneStep]): The steps to run, in order.
            tree (Path): The tree the steps run on.
            evidence (EvidenceFile): The writer of the evidence files.
            slot (HeavySlot): The heavy-work slot.
            timeout_s (int): The time one command may take, in seconds.
            lock (Optional[EndToEndLock]): The end-to-end lock, the one beside the slots when ``None``.
            scratch (Optional[ScratchFolder]): The folder of the commands' temporary files, none when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.steps = list(steps)
        self.tree = tree
        self.evidence = evidence
        self.slot = slot
        self.timeout_s = timeout_s
        self.lock = lock if lock else EndToEndLock(slot.folder)
        self.scratch = scratch
        self.verdicts: List[DoneVerdict] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _missing(self) -> List[str]:
        """List the programs of the steps that apply and are installed nowhere.

        Returns:
            List[str]: The sorted names of the missing programs.
        """
        missing: Set[str] = set()
        for step in self.steps:
            if not step.location(self.tree).is_dir():
                continue
            program = step.command.arguments[0]
            if shutil.which(program) is None:
                missing.add(program)
        self.logger.debug("Found %d missing programs.", len(missing))
        return sorted(missing)

    def _not_applicable(self, step: DoneStep, reason: str) -> DoneVerdict:
        """Build the verdict of a step that is not run.

        Args:
            step (DoneStep): The step.
            reason (str): Why it is not run.

        Returns:
            DoneVerdict: A not-applicable verdict.
        """
        self.logger.info("The step %s is not applicable.", step.name)
        return DoneVerdict(name=step.name, status=DoneStatus.NOT_APPLICABLE, reason=reason)

    def _environment(self) -> Dict[str, str]:
        """Build the variables a command is given on top of the engine's ones.

        Returns:
            Dict[str, str]: The temporary folder of the scratch folder, when there is one, and the held heavy slot.
        """
        environment: Dict[str, str] = {}
        if self.scratch is not None:
            self.scratch.apply(environment)
        self.slot.apply(environment)
        self.logger.debug("Gave a command %d variables.", len(environment))
        return environment

    async def _execute(self, step: DoneStep) -> DoneVerdict:
        """Run one step and write its evidence.

        Args:
            step (DoneStep): The step.

        Returns:
            DoneVerdict: Passed on exit code 0, failed on any other code or on a timeout.

        Raises:
            SETicketToolMissing: When the program cannot be started.
        """
        folder = step.location(self.tree)
        argv = list(step.command.arguments)
        command = FixedCommandFactory(argv, folder, self._environment()).create()
        self.logger.info("Running the step %s.", step.name)
        try:
            await asyncio.wait_for(command.execute(), self.timeout_s)
        except SEFixedCommandUnstartable as error:
            self.logger.error("The step %s cannot start: %s", step.name, type(error).__name__)
            raise SETicketToolMissing(
                f"The program {argv[0]} of the step {step.name} cannot be started.",
                "Install the named tools and run the check again.",
            ) from error
        except TimeoutError:
            self.logger.warning("The step %s timed out after %d s.", step.name, self.timeout_s)
            reason = f"The command timed out after {self.timeout_s} s."
            self.evidence.write(step.name, argv, None, reason)
            return DoneVerdict(name=step.name, status=DoneStatus.FAILED, reason=reason, evidence=step.name)
        result = command.result
        exit_code = result.exit_code if result is not None else 1
        output = result.output if result is not None else ""
        self.evidence.write(step.name, argv, exit_code, output)
        if exit_code == 0:
            self.logger.info("The step %s passed.", step.name)
            return DoneVerdict(name=step.name, status=DoneStatus.PASSED, exit_code=0, evidence=step.name)
        self.logger.warning("The step %s failed with exit code %d.", step.name, exit_code)
        return DoneVerdict(
            name=step.name,
            status=DoneStatus.FAILED,
            exit_code=exit_code,
            evidence=step.name,
            failures=ToolOutput().failures(self.evidence.clean(output), folder, self.tree),
        )

    async def _execute_alone(self, step: DoneStep) -> DoneVerdict:
        """Run one end-to-end step while holding the end-to-end lock.

        Args:
            step (DoneStep): The step.

        Returns:
            DoneVerdict: The verdict of the step.

        Raises:
            SETicketToolMissing: When the program cannot be started.

        Notes:
            - The wait for the lock does not count against the time of the command.
        """
        self.logger.debug("Taking the end-to-end lock for the step %s.", step.name)
        await self.lock.take(self.slot)
        try:
            return await self._execute(step)
        finally:
            self.lock.release()

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Check that every program is installed, then take the heavy slot when a step is heavy.

        Raises:
            SETicketToolMissing: When a program of a step that applies is installed nowhere.
        """
        missing = self._missing()
        if missing:
            names = ", ".join(missing)
            self.logger.error("Missing programs: %s.", names)
            raise SETicketToolMissing(
                f"The programs {names} are not installed.",
                "Install the named tools and run the check again.",
            )
        if any(step.heavy and step.location(self.tree).is_dir() for step in self.steps):
            self.logger.debug("A step is heavy, taking a slot.")
            await self.slot.take()

    async def run(self) -> None:
        """Run every step in order and keep one verdict per step."""
        self.verdicts = []
        failed_installs: Set[str] = set()
        for step in self.steps:
            if not step.location(self.tree).is_dir():
                reason = f"The folder {step.folder} is not in the tree."
                self.verdicts.append(self._not_applicable(step, reason))
                continue
            if step.pack in failed_installs:
                reason = f"The {self.INSTALL} step of the pack {step.pack} failed."
                self.verdicts.append(self._not_applicable(step, reason))
                continue
            verdict = await (self._execute_alone(step) if step.end_to_end else self._execute(step))
            if verdict.status == DoneStatus.FAILED and step.command.name == self.INSTALL:
                failed_installs.add(step.pack)
            self.verdicts.append(verdict)
        self.logger.info("Ran %d steps.", len(self.verdicts))

    async def close(self) -> None:
        """Give the end-to-end lock back, then the heavy slot, safe after a failed ``initialize``."""
        self.logger.debug("Releasing the end-to-end lock and the heavy slot.")
        self.lock.release()
        self.slot.release()

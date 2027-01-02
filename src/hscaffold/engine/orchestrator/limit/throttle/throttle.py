from __future__ import annotations

# Standard library imports
import asyncio
import time
from datetime import UTC, datetime, timedelta
from functools import reduce
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional, Union
from uuid import uuid4

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.ledger.ledger import ThrottleLedger
from hscaffold.engine.orchestrator.run.journal.exception import SEJournalError
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.core.config.orchestrator.throttle.config import OrchestratorThrottleConfig
from hscaffold.model.engine.orchestrator.limit.credit.hold.hold import CreditHold
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.throttle.slot.slot import ThrottleSlot
from hscaffold.model.engine.orchestrator.limit.throttle.state.state import ThrottleState
from hscaffold.model.engine.orchestrator.limit.throttle.wait.enums import ThrottleWaitReason
from hscaffold.model.engine.orchestrator.limit.throttle.wait.wait import ThrottleWait
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind
from hscaffold.model.engine.orchestrator.run.journal.journal import RunJournal


class MachineThrottle:
    """The one cap on the agents running and started per window, shared by every session and repository of the machine.

    Attributes:
        POLL_INTERVAL_S (ClassVar[float]): Seconds between two tries of ``take``.
        logger (Logger): The logger of the throttle.
        config (Optional[OrchestratorThrottleConfig]): The settings of the repository, or ``None`` for no cap.
        repository (str): The key of the repository.
        run (Optional[str]): The run (ticket id) the agents belong to, if any.
        credit (CreditCheck): The credit check whose holds apply to new agents.
        root (Path): The throttle folder every session shares.
        clock (Callable[[], datetime]): Gives the current timezone-aware UTC time.
        poll_interval_s (float): Seconds between two tries of ``take``.
        ledger (ThrottleLedger): The shared state of the throttle.
        waits (Dict[str, ThrottleWait]): The waits of this throttle's tasks, by task id.
        warnings (List[str]): The warnings of the forced starts.
        providers (List[str]): The providers asked so far.
        recorder (Optional[JournalRecorder]): The journal of the run each wait is written to, if any.

    Notes:
        - It is no runnable: it has no ``start``, ``stop`` or ``run``.
        - **A running agent is never stopped**: the caps and the holds only keep new agents waiting.
        - **A journal that is missing or cannot be written never blocks an agent**.
    """

    POLL_INTERVAL_S: ClassVar[float] = 1.0

    def __init__(
        self,
        config: Optional[OrchestratorThrottleConfig],
        repository: str,
        run: Optional[str] = None,
        credit: Optional[CreditCheck] = None,
        folder: Optional[Path] = None,
        clock: Optional[Callable[[], datetime]] = None,
        poll_interval_s: Optional[float] = None,
        recorder: Optional[JournalRecorder] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the throttle without touching the disk.

        Args:
            config (Optional[OrchestratorThrottleConfig]): The settings of the repository, ``None`` for no cap.
            repository (str): The key of the repository.
            run (Optional[str]): The run the agents belong to, if any.
            credit (Optional[CreditCheck]): The credit check, one on the home's credit folder when ``None``.
            folder (Optional[Path]): The throttle folder, ``~/.hscaffold/throttle`` when ``None``.
            clock (Optional[Callable[[], datetime]]): The UTC clock, the system's when ``None``.
            poll_interval_s (Optional[float]): The pause between two tries, ``POLL_INTERVAL_S`` when ``None``.
            recorder (Optional[JournalRecorder]): The journal of the run, nothing is recorded when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.config = config
        self.repository = repository
        self.run = run
        self.credit = credit if credit else CreditCheck(CreditPolicy())
        self.root = folder if folder is not None else Path.home() / ".hscaffold" / "throttle"
        self.clock: Callable[[], datetime] = clock if clock else self._now
        self.poll_interval_s = poll_interval_s if poll_interval_s is not None else type(self).POLL_INTERVAL_S
        self.ledger = ThrottleLedger(self.root)
        self.waits: Dict[str, ThrottleWait] = {}
        self.warnings: List[str] = []
        self.providers: List[str] = []
        self.recorder = recorder

    ############################
    # Internal Helpers Methods #
    ############################

    def _now(self) -> datetime:
        """Give the current UTC time.

        Returns:
            datetime: The system time, timezone-aware.
        """
        return datetime.now(UTC)

    def _combine(self, first: OrchestratorThrottleConfig) -> OrchestratorThrottleConfig:
        """Combine settings with those of every live repository, under the held ledger lock.

        Args:
            first (OrchestratorThrottleConfig): The settings to start from.

        Returns:
            OrchestratorThrottleConfig: The stricter value of each cap and duration.

        Raises:
            SEThrottleFolderError: When a settings file cannot be read, removed or is not valid.
        """
        combined = reduce(OrchestratorThrottleConfig.stricter, self.ledger.live_settings(), first)
        self.logger.debug("The stricter settings are %r.", combined)
        return combined

    def _register(self, config: OrchestratorThrottleConfig) -> OrchestratorThrottleConfig:
        """Register the settings of the repository, under the held ledger lock.

        Args:
            config (OrchestratorThrottleConfig): The settings of the repository.

        Returns:
            OrchestratorThrottleConfig: The settings that apply on the machine.

        Raises:
            SEThrottleFolderError: When a settings file cannot be read, written or is not valid.
        """
        self.ledger.register(self.repository, config)
        self.logger.debug("Registered the settings of %s.", self.repository)
        return self._combine(config)

    def _held(self, slot: ThrottleSlot, now: datetime, limits: OrchestratorThrottleConfig) -> bool:
        """Tell whether a slot has been held no longer than the longest hold.

        Args:
            slot (ThrottleSlot): The slot.
            now (datetime): The current time.
            limits (OrchestratorThrottleConfig): The settings that apply.

        Returns:
            bool: ``True`` when the slot still counts.
        """
        return now - slot.taken_at <= timedelta(seconds=limits.max_hold_s)

    def _wait(
        self, task: str, reason: ThrottleWaitReason, now: datetime, until: Optional[datetime] = None
    ) -> ThrottleWait:
        """Record that a task waits, keeping the time it first waited.

        Args:
            task (str): The task.
            reason (ThrottleWaitReason): Why it waits.
            now (datetime): The current time.
            until (Optional[datetime]): The end of the hold, for a rate limit.

        Returns:
            ThrottleWait: The wait.
        """
        previous = self.waits.get(task)
        wait = ThrottleWait(task=task, reason=reason, since=previous.since if previous else now, until=until)
        self.waits[task] = wait
        self.logger.debug("%s waits: %s.", task, reason.value)
        return wait

    def _hold(self, provider: str) -> Optional[CreditHold]:
        """Give the active hold of a provider, remembering that the provider was asked.

        Args:
            provider (str): The provider id.

        Returns:
            Optional[CreditHold]: The active hold, or ``None``.

        Raises:
            SECreditGrantInvalidProvider: When the provider is not a provider id.
            SECreditFolderError: When the hold cannot be read.
        """
        hold = self.credit.active_hold(provider)
        if provider not in self.providers:
            self.providers.append(provider)
        self.logger.debug("Asked the hold of %s.", provider)
        return hold

    def _decide(self, task: str, config: OrchestratorThrottleConfig) -> Union[ThrottleSlot, ThrottleWait]:
        """Decide a try under the held ledger lock.

        Args:
            task (str): The task asking.
            config (OrchestratorThrottleConfig): The settings of the repository.

        Returns:
            Union[ThrottleSlot, ThrottleWait]: The slot, or why the task waits.

        Raises:
            SEThrottleFolderError: When a file of the ledger cannot be read, written or is not valid.
        """
        limits = self._register(config)
        now = self.clock()
        running = 0
        for slot in self.ledger.live_slots():
            if self._held(slot, now, limits):
                running += 1
            elif slot.slot_id is not None:
                self.logger.warning("Removed the slot of %s, held longer than %d s.", slot.task, limits.max_hold_s)
                self.ledger.remove_slot(slot.slot_id)
        starts = self.ledger.starts(now - timedelta(seconds=limits.start_window_s))
        if limits.max_running and running >= limits.max_running:
            return self._wait(task, ThrottleWaitReason.RUNNING_FULL, now)
        if limits.max_starts_per_minute and len(starts) >= limits.max_starts_per_minute:
            return self._wait(task, ThrottleWaitReason.STARTS_SPENT, now)
        taken = ThrottleSlot(slot_id=uuid4().hex, repository=self.repository, run=self.run, task=task, taken_at=now)
        self.ledger.add_slot(taken)
        self.ledger.add_start(now)
        return taken

    def _wait_limit_s(self) -> int:
        """Give how long a task waits before it starts anyway.

        Returns:
            int: The wait limit that applies, in seconds.

        Raises:
            SEThrottleFolderError: When a file of the ledger cannot be read, written or is not valid.
        """
        limits = self.settings() or OrchestratorThrottleConfig()
        self.logger.debug("The wait limit is %d s.", limits.wait_limit_s)
        return limits.wait_limit_s

    def _force(self, task: str, warning: str) -> ThrottleSlot:
        """Let a task start without a slot, keeping why.

        Args:
            task (str): The task.
            warning (str): One sentence naming the task and why.

        Returns:
            ThrottleSlot: The forced slot, with no slot id.
        """
        self.waits.pop(task, None)
        self.warnings.append(warning)
        self.logger.warning("%s", warning)
        return ThrottleSlot(
            repository=self.repository,
            run=self.run,
            task=task,
            taken_at=self.clock(),
            forced=True,
            warning=warning,
        )

    def _measured(self, slot: ThrottleSlot, reason: Optional[ThrottleWaitReason], waited_s: float) -> ThrottleSlot:
        """Stamp a slot with the wait of its agent and write that wait to the journal of the run.

        Args:
            slot (ThrottleSlot): The granted or forced slot.
            reason (Optional[ThrottleWaitReason]): Why the agent last waited, ``None`` when it never did.
            waited_s (float): The seconds since the first try.

        Returns:
            ThrottleSlot: The slot with its wait, unchanged when the agent never waited.

        Notes:
            - A journal that fails is reported at ``WARNING`` and changes nothing of the slot.
        """
        if reason is None:
            self.logger.debug("%s did not wait.", slot.task)
            return slot
        measured = slot.model_copy(update={"waited_s": waited_s, "wait_reason": reason})
        self.logger.debug("%s waited %.3f s.", slot.task, waited_s)
        if self.recorder is None:
            return measured
        try:
            self.recorder.record_event(
                JournalEventKind.THROTTLE_WAIT, reason=reason.value, task=slot.task, waited_s=waited_s
            )
        except SEJournalError as error:
            self.logger.warning("The wait of %s is not in the journal: %s.", slot.task, type(error).__name__)
        return measured

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def folder(self) -> Path:
        """Give the throttle folder.

        Returns:
            Path: The folder every session shares.
        """
        return self.root

    @property
    def waiting(self) -> List[ThrottleWait]:
        """Give the waits of this throttle's tasks that wait now.

        Returns:
            List[ThrottleWait]: A copy of the waits, in the order the tasks first waited.
        """
        return list(self.waits.values())

    def settings(self) -> Optional[OrchestratorThrottleConfig]:
        """Register the settings of the repository and give those that apply on the machine.

        Returns:
            Optional[OrchestratorThrottleConfig]: The stricter of every live repository's settings, its own included,
                or ``None`` when the repository has none.

        Raises:
            SEThrottleFolderError: When a settings file cannot be read, written or is not valid.
            SELockTimeoutError: When the ledger lock is not taken in time.
            SELockUnavailableError: When the folder or the lock file cannot be created.
        """
        if self.config is None:
            self.logger.debug("%s has no throttle settings.", self.repository)
            return None
        self.ledger.lock()
        try:
            limits = self._register(self.config)
        finally:
            self.ledger.unlock()
        self.logger.debug("Gave the settings that apply to %s.", self.repository)
        return limits

    def try_take(self, task: str, provider: Optional[str] = None) -> Union[ThrottleSlot, ThrottleWait]:
        """Try once to take a slot for an agent.

        Args:
            task (str): The task of the agent.
            provider (Optional[str]): The provider the agent calls, whose rate-limit hold applies.

        Returns:
            Union[ThrottleSlot, ThrottleWait]: The slot, or why the task waits.

        Raises:
            SEThrottleFolderError: When a file of the ledger cannot be read, written or is not valid.
            SELockTimeoutError: When the ledger lock is not taken in time.
            SELockUnavailableError: When the folder or the lock file cannot be created.
            SECreditGrantInvalidProvider: When the provider is not a provider id.
            SECreditFolderError: When the hold cannot be read.

        Notes:
            - A repository with no settings is let through, unless held, without touching the throttle folder.
        """
        hold = self._hold(provider) if provider is not None else None
        if hold is not None:
            return self._wait(task, ThrottleWaitReason.RATE_LIMITED, self.clock(), hold.until)
        outcome: Union[ThrottleSlot, ThrottleWait]
        if self.config is None:
            outcome = ThrottleSlot(repository=self.repository, run=self.run, task=task, taken_at=self.clock())
        else:
            self.ledger.lock()
            try:
                outcome = self._decide(task, self.config)
            finally:
                self.ledger.unlock()
        if isinstance(outcome, ThrottleSlot):
            self.waits.pop(task, None)
            self.logger.info("Let %s start.", task)
        return outcome

    def give_back(self, slot: ThrottleSlot) -> None:
        """Give a slot back.

        Args:
            slot (ThrottleSlot): The slot to give back.

        Raises:
            SEThrottleFolderError: When a file of the slot cannot be removed.
            SELockTimeoutError: When the ledger lock is not taken in time.
            SELockUnavailableError: When the folder or the lock file cannot be created.

        Notes:
            - A slot with no id, or already gone, changes nothing.
        """
        if slot.slot_id is None:
            self.logger.debug("%s took no slot, nothing to give back.", slot.task)
            return
        self.ledger.lock()
        try:
            self.ledger.remove_slot(slot.slot_id)
        finally:
            self.ledger.unlock()
        self.logger.info("%s gave back its slot.", slot.task)

    def give_back_run(self, journal: RunJournal) -> List[str]:
        """Give back the slots of the running tasks of a stopped run of this repository.

        Args:
            journal (RunJournal): The journal of the run.

        Returns:
            List[str]: The ids of the tasks whose slot was given back, sorted.

        Raises:
            SEThrottleFolderError: When a slot file cannot be read, removed or is not valid.
            SELockTimeoutError: When the ledger lock is not taken in time.
            SELockUnavailableError: When the folder or the lock file cannot be created.
        """
        if self.config is None:
            self.logger.debug("%s has no throttle settings, so it holds no slot.", self.repository)
            return []
        running = {task.id for task in journal.tasks if task.state == JournalTaskState.RUNNING}
        given: List[str] = []
        self.ledger.lock()
        try:
            for slot in self.ledger.live_slots():
                if (
                    slot.slot_id is not None
                    and slot.repository == self.repository
                    and slot.run == journal.ticket
                    and slot.task in running
                ):
                    self.ledger.remove_slot(slot.slot_id)
                    given.append(slot.task)
        finally:
            self.ledger.unlock()
        self.logger.info("Gave back %d slots of the run %s.", len(given), journal.ticket)
        return sorted(given)

    def state(self) -> ThrottleState:
        """Give the figures of the throttle now.

        Returns:
            ThrottleState: The agents running, the starts, the caps, the hold, the waits and the warnings.

        Raises:
            SEThrottleFolderError: When a file of the ledger cannot be read, written or is not valid.
            SELockTimeoutError: When the ledger lock is not taken in time.
            SELockUnavailableError: When the folder or the lock file cannot be created.
            SECreditFolderError: When a hold cannot be read.

        Notes:
            - With no settings, an absent throttle folder is not created.
        """
        defaults = OrchestratorThrottleConfig()
        running, starts, max_running, max_starts, window_s = 0, 0, 0, 0, defaults.start_window_s
        if self.config is not None or self.root.is_dir():
            self.ledger.lock()
            try:
                limits = self._combine(defaults) if self.config is None else self._register(self.config)
                if self.config is not None:
                    max_running, max_starts = limits.max_running, limits.max_starts_per_minute
                    window_s = limits.start_window_s
                now = self.clock()
                running = sum(self._held(slot, now, limits) for slot in self.ledger.live_slots())
                recent = self.ledger.starts(now - timedelta(seconds=limits.start_window_s))
                starts = sum(moment > now - timedelta(seconds=window_s) for moment in recent)
            finally:
                self.ledger.unlock()
        holds = [hold for hold in map(self._hold, list(self.providers)) if hold is not None]
        latest = max(holds, key=lambda hold: hold.until, default=None)
        self.logger.debug("%d agents run and %d started in the window.", running, starts)
        return ThrottleState(
            running=running,
            max_running=max_running,
            starts=starts,
            max_starts=max_starts,
            window_s=window_s,
            hold_until=latest.until if latest else None,
            hold_met_by=latest.met_by if latest else None,
            waits=self.waiting,
            warnings=list(self.warnings),
        )

    async def take(self, task: str, provider: Optional[str] = None) -> ThrottleSlot:
        """Wait until the agent may start.

        Args:
            task (str): The task of the agent.
            provider (Optional[str]): The provider the agent calls, whose rate-limit hold applies.

        Returns:
            ThrottleSlot: The slot, or a forced one past the wait limit or when the throttle itself fails.

        Notes:
            - **The throttle's own failure never blocks the work**: the agent starts, with a warning.
            - After a wait, the slot holds how long the agent waited and why it last did.
        """
        started = time.monotonic()
        reason: Optional[ThrottleWaitReason] = None
        while True:
            try:
                outcome = self.try_take(task, provider)
                if isinstance(outcome, ThrottleSlot):
                    return self._measured(outcome, reason, time.monotonic() - started)
                reason = outcome.reason
                limit_s = self._wait_limit_s()
            except SEError as error:
                forced = self._force(
                    task, f"{task} starts without a slot because the throttle failed with {type(error).__name__}."
                )
                return self._measured(forced, reason, time.monotonic() - started)
            remaining_s = limit_s - (time.monotonic() - started)
            if remaining_s <= 0:
                forced = self._force(task, f"{task} starts without a slot after waiting {limit_s} s: {reason.value}.")
                return self._measured(forced, reason, time.monotonic() - started)
            self.logger.debug("%s waits: %s", task, outcome.summary)
            await asyncio.sleep(min(self.poll_interval_s, remaining_s))

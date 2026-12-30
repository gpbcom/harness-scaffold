from __future__ import annotations

# Standard library imports
import asyncio
import math
import time
from datetime import UTC, datetime, timedelta
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional, Union
from uuid import uuid4

# First-party imports
from hscaffold.engine.orchestrator.limit.credit.exception import (
    SECreditDelayError,
    SECreditShareAboveBudgetError,
    SECreditTimeoutError,
)
from hscaffold.engine.orchestrator.limit.credit.ledger.ledger import CreditLedger
from hscaffold.model.engine.orchestrator.limit.credit.budget.budget import CreditBudget
from hscaffold.model.engine.orchestrator.limit.credit.grant.exception import SECreditGrantInvalidProvider
from hscaffold.model.engine.orchestrator.limit.credit.grant.grant import CreditGrant
from hscaffold.model.engine.orchestrator.limit.credit.hold.hold import CreditHold
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.credit.share.share import CreditShare
from hscaffold.model.engine.orchestrator.limit.credit.wait.enums import CreditWaitReason
from hscaffold.model.engine.orchestrator.limit.credit.wait.wait import CreditWait


class CreditCheck:
    """The one credit check per provider, shared by every session and every run of the machine.

    Attributes:
        POLL_INTERVAL_S (ClassVar[float]): Seconds between two tries of ``take``.
        logger (Logger): The logger of the check.
        policy (CreditPolicy): The budgets and the back-off.
        root (Path): The credit folder every session shares.
        clock (Callable[[], datetime]): Gives the current timezone-aware UTC time.
        poll_interval_s (float): Seconds between two tries of ``take``.
        ledgers (Dict[str, CreditLedger]): The ledger of each provider, kept for the life of the check.
        waits (Dict[str, CreditWait]): The waits of this check's tasks, by task id.

    Notes:
        - It is no runnable: it has no ``start``, ``stop`` or ``run``.
        - **A running agent is never stopped**: a rate limit only holds new agents.
        - A hold is never lengthened while it is active.
    """

    POLL_INTERVAL_S: ClassVar[float] = 0.5

    def __init__(
        self,
        policy: CreditPolicy,
        folder: Optional[Path] = None,
        clock: Optional[Callable[[], datetime]] = None,
        poll_interval_s: Optional[float] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check without touching the disk.

        Args:
            policy (CreditPolicy): The budgets and the back-off.
            folder (Optional[Path]): The credit folder, ``~/.hscaffold/credits`` when ``None``.
            clock (Optional[Callable[[], datetime]]): The UTC clock, the system's when ``None``.
            poll_interval_s (Optional[float]): The pause between two tries, ``POLL_INTERVAL_S`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.policy = policy
        self.root = folder if folder is not None else Path.home() / ".hscaffold" / "credits"
        self.clock: Callable[[], datetime] = clock if clock else self._now
        self.poll_interval_s = poll_interval_s if poll_interval_s is not None else type(self).POLL_INTERVAL_S
        self.ledgers: Dict[str, CreditLedger] = {}
        self.waits: Dict[str, CreditWait] = {}

    ############################
    # Internal Helpers Methods #
    ############################

    def _now(self) -> datetime:
        """Give the current UTC time.

        Returns:
            datetime: The system time, timezone-aware.
        """
        return datetime.now(UTC)

    def _ledger(self, provider: str) -> CreditLedger:
        """Give the ledger of a provider, after checking its id.

        Args:
            provider (str): The provider id.

        Returns:
            CreditLedger: The ledger kept for the provider.

        Raises:
            SECreditGrantInvalidProvider: When the provider is not a provider id.
        """
        if not isinstance(provider, str) or not CreditPolicy.PROVIDER_ID.match(provider):
            self.logger.error("Invalid provider %r.", provider)
            raise SECreditGrantInvalidProvider(
                f"Invalid provider: {provider!r}.",
                "Must be lowercase words joined by hyphens.",
            )
        ledger = self.ledgers.get(provider)
        if ledger is None:
            ledger = CreditLedger(self.root / provider)
            self.ledgers[provider] = ledger
        return ledger

    def _check_delay(self, delay_s: Optional[float]) -> None:
        """Check a delay given by the provider.

        Args:
            delay_s (Optional[float]): The delay, or ``None``.

        Raises:
            SECreditDelayError: When it is a bool, negative, NaN or infinite.
        """
        if delay_s is None:
            return
        if (
            isinstance(delay_s, bool)
            or not isinstance(delay_s, (int, float))
            or not math.isfinite(delay_s)
            or delay_s < 0
        ):
            self.logger.error("Invalid delay %r.", delay_s)
            raise SECreditDelayError(
                f"Invalid delay: {delay_s!r}.",
                "Must be a finite number of seconds of at least 0.",
            )

    def _decide(
        self, ledger: CreditLedger, provider: str, task: str, share: CreditShare
    ) -> Union[CreditGrant, CreditWait]:
        """Decide a try under the held ledger lock.

        Args:
            ledger (CreditLedger): The provider's ledger, locked.
            provider (str): The provider id.
            task (str): The task asking.
            share (CreditShare): The share asked.

        Returns:
            Union[CreditGrant, CreditWait]: The grant, or why it waits.

        Raises:
            SECreditShareAboveBudgetError: When the share is above the whole budget.
        """
        now = self.clock()
        hold = ledger.read_hold()
        if hold is not None and hold.until > now:
            self.logger.debug("%s waits: %s is rate limited until %s.", task, provider, hold.until)
            return CreditWait(task=task, provider=provider, reason=CreditWaitReason.RATE_LIMITED, until=hold.until)
        budget = self.policy.budget_for(provider)
        if budget is None:
            self.logger.debug("%s has no budget for %s.", task, provider)
            return CreditGrant(provider=provider, task=task, share=share, taken_at=now, share_id=None)
        self._check_above(budget, provider, share)
        live = ledger.live_shares()
        requests = sum(grant.share.requests_per_minute for grant in live) + share.requests_per_minute
        tokens = sum(grant.share.tokens_per_minute for grant in live) + share.tokens_per_minute
        if budget.requests_per_minute is not None and requests > budget.requests_per_minute:
            self.logger.debug("%s waits: requests per minute of %s spent.", task, provider)
            return CreditWait(task=task, provider=provider, reason=CreditWaitReason.REQUESTS_SPENT)
        if budget.tokens_per_minute is not None and tokens > budget.tokens_per_minute:
            self.logger.debug("%s waits: tokens per minute of %s spent.", task, provider)
            return CreditWait(task=task, provider=provider, reason=CreditWaitReason.TOKENS_SPENT)
        grant = CreditGrant(provider=provider, task=task, share=share, taken_at=now, share_id=uuid4().hex)
        ledger.add_share(grant)
        return grant

    def _check_above(self, budget: CreditBudget, provider: str, share: CreditShare) -> None:
        """Refuse a share above the whole budget.

        Args:
            budget (CreditBudget): The provider's budget.
            provider (str): The provider id.
            share (CreditShare): The share asked.

        Raises:
            SECreditShareAboveBudgetError: When a limit of the share is above the budget's.
        """
        above_requests = (
            budget.requests_per_minute is not None and share.requests_per_minute > budget.requests_per_minute
        )
        above_tokens = budget.tokens_per_minute is not None and share.tokens_per_minute > budget.tokens_per_minute
        if above_requests or above_tokens:
            self.logger.error("A share is above the whole budget of %s.", provider)
            raise SECreditShareAboveBudgetError(
                f"The share is above the whole budget of {provider}.",
                "Lower the share of the agent, or raise the budget.",
            )

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def folder(self) -> Path:
        """Give the credit folder.

        Returns:
            Path: The folder every session shares.
        """
        return self.root

    @property
    def waiting(self) -> List[CreditWait]:
        """Give the waits of this check's tasks that wait now.

        Returns:
            List[CreditWait]: A copy of the waits, in the order the tasks first waited.
        """
        return list(self.waits.values())

    def try_take(self, provider: str, task: str, share: CreditShare) -> Union[CreditGrant, CreditWait]:
        """Try once to take a share of the provider's budget.

        Args:
            provider (str): The provider id.
            task (str): The task asking.
            share (CreditShare): The share asked.

        Returns:
            Union[CreditGrant, CreditWait]: The grant, or why the task waits.

        Notes:
            - It works under the provider's ledger lock.
            - A provider with no budget and no hold is granted without touching the disk.
        """
        ledger = self._ledger(provider)
        if self.policy.budget_for(provider) is None and not (ledger.folder / CreditLedger.HOLD_NAME).is_file():
            self.logger.debug("%s has no budget for %s and no hold.", task, provider)
            self.waits.pop(task, None)
            return CreditGrant(provider=provider, task=task, share=share, taken_at=self.clock(), share_id=None)
        ledger.lock()
        try:
            outcome = self._decide(ledger, provider, task, share)
        finally:
            ledger.unlock()
        match outcome:
            case CreditWait():
                self.waits[task] = outcome
            case CreditGrant():
                self.waits.pop(task, None)
                self.logger.info("Granted %s a share of %s.", task, provider)
        return outcome

    def shares(self, provider: str) -> List[CreditGrant]:
        """List the live shares of a provider, every session's included.

        Args:
            provider (str): The provider id.

        Returns:
            List[CreditGrant]: The live shares.
        """
        ledger = self._ledger(provider)
        ledger.lock()
        try:
            live = ledger.live_shares()
        finally:
            ledger.unlock()
        self.logger.debug("Found %d live shares of %s.", len(live), provider)
        return live

    def give_back(self, grant: CreditGrant) -> None:
        """Give a share back, resetting the back-off of an agent that met no rate limit.

        Args:
            grant (CreditGrant): The grant to give back.
        """
        if grant.share_id is None:
            self.logger.debug("%s took no share, nothing to give back.", grant.task)
            return
        ledger = self._ledger(grant.provider)
        ledger.lock()
        try:
            ledger.remove_share(grant)
            hold = ledger.read_hold()
            if hold is not None and hold.backoff_step > 0 and hold.reported_at < grant.taken_at:
                reset = CreditHold(until=hold.until, reported_at=hold.reported_at, backoff_step=0, met_by=hold.met_by)
                ledger.write_hold(reset)
                self.logger.debug("Reset the back-off of %s.", grant.provider)
        finally:
            ledger.unlock()
        self.logger.info("%s gave back its share of %s.", grant.task, grant.provider)

    def active_hold(self, provider: str) -> Optional[CreditHold]:
        """Give the hold of a provider that still stops new agents.

        Args:
            provider (str): The provider id.

        Returns:
            Optional[CreditHold]: The hold whose ``until`` is after now, else ``None``.

        Raises:
            SECreditGrantInvalidProvider: When the provider is not a provider id.
            SECreditFolderError: When the hold cannot be read.

        Notes:
            - A provider with no ``hold.json`` is answered without touching the disk.
        """
        ledger = self._ledger(provider)
        if not (ledger.folder / CreditLedger.HOLD_NAME).is_file():
            self.logger.debug("%s has no hold.", provider)
            return None
        ledger.lock()
        try:
            hold = ledger.read_hold()
        finally:
            ledger.unlock()
        if hold is None or not hold.active(self.clock()):
            self.logger.debug("%s has no active hold.", provider)
            return None
        self.logger.debug("%s is held until %s.", provider, hold.until)
        return hold

    def report_rate_limit(
        self, provider: str, delay_s: Optional[float] = None, task: Optional[str] = None
    ) -> CreditHold:
        """Hold every session's new agents after a rate-limit answer.

        Args:
            provider (str): The provider id.
            delay_s (Optional[float]): The delay the provider gives, or ``None`` for the back-off.
            task (Optional[str]): The task that met the rate limit, if known.

        Returns:
            CreditHold: The hold written, or the active one left unchanged.

        Raises:
            SECreditDelayError: When the delay is a bool, negative, NaN or infinite.

        Notes:
            - **It never stops, gives back or changes a grant.**
            - **An answer met during an active hold writes nothing**: no later end and no back-off step.
        """
        self._check_delay(delay_s)
        ledger = self._ledger(provider)
        ledger.lock()
        try:
            now = self.clock()
            current = ledger.read_hold()
            if current is not None and current.active(now):
                self.logger.debug("%s is already held until %s.", provider, current.until)
                return current
            step = current.backoff_step if current is not None else 0
            if delay_s is not None:
                until = now + timedelta(seconds=delay_s)
            else:
                until = now + timedelta(seconds=self.policy.backoff_s(step))
                step += 1
            hold = CreditHold(until=until, reported_at=now, backoff_step=step, met_by=task)
            ledger.write_hold(hold)
        finally:
            ledger.unlock()
        self.logger.info("Holding %s until %s.", provider, hold.until)
        return hold

    async def take(
        self, provider: str, task: str, share: CreditShare, timeout_s: Optional[float] = None
    ) -> CreditGrant:
        """Wait until a share is granted.

        Args:
            provider (str): The provider id.
            task (str): The task asking.
            share (CreditShare): The share asked.
            timeout_s (Optional[float]): Seconds to wait, for ever when ``None``.

        Returns:
            CreditGrant: The grant.

        Raises:
            SECreditTimeoutError: When no grant came within the timeout.
        """
        started = time.monotonic()
        while True:
            outcome = self.try_take(provider, task, share)
            if isinstance(outcome, CreditGrant):
                return outcome
            if timeout_s is not None and time.monotonic() - started >= timeout_s:
                self.waits.pop(task, None)
                self.logger.error("%s waited %s seconds for %s.", task, timeout_s, provider)
                raise SECreditTimeoutError(
                    f"{task} waited {timeout_s} seconds for credit of {provider}.",
                    "Try again later, or raise the budget.",
                )
            self.logger.debug("%s waits %s seconds: %s.", task, self.poll_interval_s, outcome.summary)
            await asyncio.sleep(self.poll_interval_s)

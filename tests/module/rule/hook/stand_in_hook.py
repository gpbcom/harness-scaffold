from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger
from typing import List, Optional

# First-party imports
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.hook import Hook


class StandInHook(Hook):
    """A hook with a given name and decision, which records what it received.

    Attributes:
        decision (HookDecision): The decision it returns.
        events (List[HookEvent]): The events it received.
        settings (List[RuleHooksConfig]): The settings it received.
        delay_s (float): The time it waits before it answers, in seconds.
    """

    def __init__(
        self,
        name: HookName,
        decision: HookDecision,
        logger: Optional[Logger] = None,
        *,
        fails_closed: bool = False,
        time_limit_s: Optional[float] = None,
        delay_s: float = 0.0,
        module: str = "rules",
    ) -> None:
        """Create the stand-in.

        Args:
            name (HookName): The name it answers to.
            decision (HookDecision): The decision it returns.
            logger (Optional[Logger]): The logger.
            fails_closed (bool): Whether an unreadable event or a timeout refuses.
            time_limit_s (Optional[float]): The time limit of its decision, in seconds.
            delay_s (float): The time it waits before it answers, in seconds.
            module (str): The module that switches it, rules, tickets or board.
        """
        super().__init__(logger)
        self.NAME = name  # type: ignore[misc]
        self.FAILS_CLOSED = fails_closed  # type: ignore[misc]
        self.TIME_LIMIT_S = time_limit_s  # type: ignore[misc]
        self.MODULE = module  # type: ignore[misc]
        self.delay_s = delay_s
        self.decision = decision
        self.events: List[HookEvent] = []
        self.settings: List[RuleHooksConfig] = []

    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision:
        """Record the call and return the given decision.

        Args:
            event (HookEvent): The event.
            settings (RuleHooksConfig): The settings.

        Returns:
            HookDecision: The given decision.
        """
        self.events.append(event)
        self.settings.append(settings)
        if self.delay_s > 0:
            await asyncio.sleep(self.delay_s)
        return self.decision

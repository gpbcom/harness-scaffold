from __future__ import annotations

# Standard library imports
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
    """

    def __init__(self, name: HookName, decision: HookDecision, logger: Optional[Logger] = None) -> None:
        """Create the stand-in.

        Args:
            name (HookName): The name it answers to.
            decision (HookDecision): The decision it returns.
            logger (Optional[Logger]): The logger.
        """
        super().__init__(logger)
        self.NAME = name  # type: ignore[misc]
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
        return self.decision

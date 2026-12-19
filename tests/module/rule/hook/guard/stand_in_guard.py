from __future__ import annotations

# Standard library imports
from logging import Logger
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.guard.guard import GuardHook


class StandInGuard(GuardHook):
    """A guard that allows everything and shows the helpers of its base.

    Attributes:
        NAME (HookName): The name it answers to.
    """

    NAME = HookName.FORMAT_EDITED

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the stand-in.

        Args:
            logger (Optional[Logger]): The logger.
        """
        super().__init__(logger)

    def refuse(self, what: str, rule: str, allowed: str) -> HookDecision:
        """Return the refusal of the base.

        Args:
            what (str): What was refused.
            rule (str): The rule.
            allowed (str): The allowed way.

        Returns:
            HookDecision: The refusal.
        """
        return self._refusal(what, rule, allowed)

    def allow(self, messages: Optional[List[str]] = None) -> HookDecision:
        """Return the allowance of the base.

        Args:
            messages (Optional[List[str]]): The messages.

        Returns:
            HookDecision: The allowance.
        """
        return self._allowed(messages)

    def root(self, cwd: str) -> Path:
        """Return the project root of the base.

        Args:
            cwd (str): The folder to start from.

        Returns:
            Path: The project root.
        """
        return self._project_root(cwd)

    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision:
        """Allow every event.

        Args:
            event (HookEvent): The event.
            settings (RuleHooksConfig): The settings.

        Returns:
            HookDecision: An allowance.
        """
        return self._allowed()

from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName
from hscaffold.model.module.rule.hook.event.event import HookEvent


class Hook(ABC):
    """The base of every hook: it reads a tool-neutral event and returns a decision.

    Attributes:
        NAME (ClassVar[HookName]): The name the hook answers to.
        MODULE (ClassVar[str]): The key of ``ModulesConfig`` that switches the hook: rules, tickets or board.
        FAILS_CLOSED (ClassVar[bool]): Whether an unreadable event or a timeout refuses, instead of allowing.
        TIME_LIMIT_S (ClassVar[Optional[float]]): The time the engine gives the hook, in seconds, none by default.
        logger (Logger): The logger of the hook.

    Notes:
        - A hook knows nothing of the AI coding tool: the adapters read and write the tool's own shapes.
        - **No value of an event is logged**, only keys, paths and counts.
    """

    NAME: ClassVar[HookName]
    MODULE: ClassVar[str] = "rules"
    FAILS_CLOSED: ClassVar[bool] = False
    TIME_LIMIT_S: ClassVar[Optional[float]] = None

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the hook.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision:
        """Decide what the tool does after an event.

        Args:
            event (HookEvent): The event the tool sent.
            settings (RuleHooksConfig): The hook settings of ``harness.yaml``.

        Returns:
            HookDecision: The verdict, with its messages.
        """

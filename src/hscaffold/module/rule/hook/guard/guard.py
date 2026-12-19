from __future__ import annotations

# Standard library imports
from abc import ABC
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookVerdict
from hscaffold.module.rule.hook.hook import Hook


class GuardHook(Hook, ABC):
    """The base of the hooks that refuse a tool call: they fail closed and answer within a time limit.

    Attributes:
        CONFIG_FILE (ClassVar[str]): The name of the file that marks the project root.
        FAILS_CLOSED (ClassVar[bool]): Always true: an unreadable event or a timeout refuses.
        TIME_LIMIT_S (ClassVar[Optional[float]]): The time the engine gives a guard, in seconds.
        logger (Logger): The logger of the guard.

    Notes:
        - ``decide`` stays abstract: each guard writes its own.
        - **No command and no content of a path is logged**, only that a refusal was made.
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    FAILS_CLOSED: ClassVar[bool] = True
    TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the guard.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refusal(self, what: str, rule: str, allowed: str) -> HookDecision:
        """Build the refusal of a tool call.

        Args:
            what (str): What was refused.
            rule (str): The rule that refuses it.
            allowed (str): What is allowed instead.

        Returns:
            HookDecision: The refusal, with the three lines the tool shows.
        """
        self.logger.info("The guard %s refused a tool call.", type(self).__name__)
        return HookDecision(verdict=HookVerdict.REFUSE, messages=[what, f"Rule: {rule}", f"Allowed: {allowed}"])

    def _allowed(self, messages: Optional[List[str]] = None) -> HookDecision:
        """Build the allowance of a tool call.

        Args:
            messages (Optional[List[str]]): The lines to show the tool, none by default.

        Returns:
            HookDecision: The allowance.
        """
        return HookDecision(verdict=HookVerdict.ALLOW, messages=list(messages) if messages else [])

    def _project_root(self, cwd: str) -> Path:
        """Find the project root from a folder.

        Args:
            cwd (str): The folder to start from.

        Returns:
            Path: The nearest folder from ``cwd`` upwards that holds the config file, else ``cwd`` itself.
        """
        start = Path(cwd)
        for folder in [start, *start.parents]:
            if (folder / self.CONFIG_FILE).is_file():
                self.logger.debug("Found the project root %s.", folder)
                return folder
        self.logger.debug("No %s found above %s.", self.CONFIG_FILE, start)
        return start

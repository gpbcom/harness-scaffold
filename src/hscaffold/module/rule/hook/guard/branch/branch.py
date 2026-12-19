from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Sequence

# First-party imports
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.guard.branch.job.factory.factory import BranchSyncJobFactory
from hscaffold.module.rule.hook.hook import Hook


class SyncBranchesHook(Hook):
    """Prune and rebase the local branches in the background when a session starts.

    Attributes:
        NAME (ClassVar[HookName]): The name the hook answers to.
        MODULE (ClassVar[str]): The key of ``ModulesConfig`` that switches the hook.
        TIME_LIMIT_S (ClassVar[Optional[float]]): The time the engine gives the hook, in seconds.
        NO_COMMAND_MESSAGE (ClassVar[str]): The message when there is no command.
        FAILED_MESSAGE (ClassVar[str]): The message when the command could not be started.
        command (Optional[Sequence[str]]): The command that synchronises the branches, none by default.
        logger (Logger): The logger of the hook.

    Notes:
        - The hook always allows.
        - The command is built by P6, so none is set by default.
        - **Only the program's name is ever logged.**
    """

    NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES
    MODULE: ClassVar[str] = "board"
    TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0
    NO_COMMAND_MESSAGE: ClassVar[str] = "The branches were not synchronised: the branch verdicts do not exist yet."
    FAILED_MESSAGE: ClassVar[str] = "The branches could not be synchronised."

    def __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None:
        """Create the hook.

        Args:
            command (Optional[Sequence[str]]): The program and its arguments, none by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.command = command
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision:
        """Start the synchronisation in the background and allow.

        Args:
            event (HookEvent): The event the tool sent.
            settings (RuleHooksConfig): The hook settings of ``harness.yaml``.

        Returns:
            HookDecision: Always an allow, with a message when nothing was started.
        """
        if not self.command:
            self.logger.info("No synchronisation command is set.")
            return HookDecision(verdict=HookVerdict.ALLOW, messages=[self.NO_COMMAND_MESSAGE])
        job = BranchSyncJobFactory(self.command, Path(event.cwd)).create()
        await job.execute()
        if not job.started:
            self.logger.warning("The synchronisation did not start.")
            return HookDecision(verdict=HookVerdict.ALLOW, messages=[self.FAILED_MESSAGE])
        return HookDecision(verdict=HookVerdict.ALLOW, messages=[])

from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from functools import partial
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, Optional

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.orchestrator.notify.notification.notification import NotificationBuilder
from hscaffold.engine.orchestrator.notify.notify import Notifier
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException
from hscaffold.model.core.config.orchestrator.notify.config import OrchestratorNotifyConfig
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.hook import Hook


class NotifyHook(Hook):
    """Forward a notification event of the tool to the sinks of ``orchestrator.notify``.

    Attributes:
        NAME (ClassVar[HookName]): The name the hook answers to.
        MODULE (ClassVar[str]): The module that switches the hook.
        FAILS_CLOSED (ClassVar[bool]): An unreadable event or a timeout allows.
        TIME_LIMIT_S (ClassVar[float]): The time the engine gives the hook, in seconds.
        CONFIG_FILE (ClassVar[str]): The name of the project's configuration file.
        clock (Callable[[], datetime]): Gives the current time, with its time zone.
        logger (Logger): The logger of the hook.

    Notes:
        - **No text of the tool's event is forwarded**: the engine writes the summary of the notification.
        - The hook always allows, whether the notification is sent or not.
    """

    NAME: ClassVar[HookName] = HookName.NOTIFY
    MODULE: ClassVar[str] = "rules"
    FAILS_CLOSED: ClassVar[bool] = False
    TIME_LIMIT_S: ClassVar[float] = 15.0
    CONFIG_FILE: ClassVar[str] = "harness.yaml"

    def __init__(self, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None:
        """Create the hook.

        Args:
            clock (Optional[Callable[[], datetime]]): Gives the current time, the current UTC time when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.clock = clock if clock else partial(datetime.now, UTC)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _settings(self, cwd: Path) -> Optional[OrchestratorNotifyConfig]:
        """Load the settings of ``orchestrator.notify`` from the ``harness.yaml`` of a folder.

        Args:
            cwd (Path): The folder.

        Returns:
            Optional[OrchestratorNotifyConfig]: The settings, ``None`` when the file is missing, unusable or sets none.
        """
        path = cwd / self.CONFIG_FILE
        if not path.exists():
            self.logger.debug("There is no %s in the folder, so nothing is sent.", self.CONFIG_FILE)
            return None
        try:
            config = HarnessConfigFile().load(path)
        except (SEHarnessFileError, SEInvalidHarnessConfigException) as error:
            self.logger.warning("The configuration is unusable (%s), so nothing is sent.", type(error).__name__)
            return None
        if config.orchestrator is None or config.orchestrator.notify is None:
            self.logger.debug("No sink of orchestrator.notify is set, so nothing is sent.")
            return None
        return config.orchestrator.notify

    ############################
    # Publicly Exposed Methods #
    ############################

    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision:
        """Tell the sinks that the tool needs the person's input, then allow.

        Args:
            event (HookEvent): The event of the tool, read for its folder and its tool only.
            settings (RuleHooksConfig): The hook settings of ``harness.yaml``, not used.

        Returns:
            HookDecision: The allowance with no message.
        """
        allowed = HookDecision(verdict=HookVerdict.ALLOW, messages=[])
        root = Path(event.cwd)
        config = self._settings(root)
        if config is None:
            return allowed
        notification = NotificationBuilder(self.clock).build(
            event=NotifyEvent.TOOL_NEEDS_INPUT,
            project=root.name,
            moment=self.clock().isoformat(),
            tool=event.tool,
        )
        sent = await Notifier(root, config).send(notification)
        self.logger.info("Forwarded a notification of the tool, %d told to a sink.", len(sent))
        return allowed

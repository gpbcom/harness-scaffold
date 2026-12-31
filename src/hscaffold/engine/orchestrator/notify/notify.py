from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.engine.orchestrator.notify.exception import SENotifyLedgerUnreadableError, SENotifySinkFailedError
from hscaffold.engine.orchestrator.notify.ledger.ledger import NotifyLedgerFile
from hscaffold.engine.orchestrator.notify.sink.command.command import CommandSink
from hscaffold.engine.orchestrator.notify.sink.sink import NotifySink
from hscaffold.engine.orchestrator.notify.sink.webhook.webhook import WebhookSink
from hscaffold.model.core.config.orchestrator.notify.config import OrchestratorNotifyConfig
from hscaffold.model.core.config.orchestrator.notify.enums import NotifySinkKind
from hscaffold.model.engine.orchestrator.notify.ledger.ledger import NotifyLedger
from hscaffold.model.engine.orchestrator.notify.notification.notification import Notification


class Notifier:
    """Tells the person each moment once through the sinks of ``orchestrator.notify``.

    Attributes:
        config (Optional[OrchestratorNotifyConfig]): The settings, ``None`` when the key is absent.
        ledger (NotifyLedgerFile): The file of the notifications already dealt with.
        sinks (List[NotifySink]): The sinks.
        logger (Logger): Logger of the notifier.

    Notes:
        - A notification that fails is tried once more by the next call, then dropped.
        - The ledger holds no sink, so a retry goes to every sink that accepts the event.
    """

    def __init__(
        self,
        root: Path,
        config: Optional[OrchestratorNotifyConfig] = None,
        ledger: Optional[NotifyLedgerFile] = None,
        sinks: Optional[List[NotifySink]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the notifier.

        Args:
            root (Path): The checkout whose git folder holds the ledger.
            config (Optional[OrchestratorNotifyConfig]): The settings, ``None`` when the key is absent.
            ledger (Optional[NotifyLedgerFile]): The ledger file, that of ``root`` when ``None``.
            sinks (Optional[List[NotifySink]]): The sinks, those of ``config`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.config = config
        self.ledger = ledger if ledger else NotifyLedgerFile(root)
        self.sinks = self._configured_sinks() if sinks is None else sinks

    ############################
    # Internal Helpers Methods #
    ############################

    def _configured_sinks(self) -> List[NotifySink]:
        """Build one sink for each sink of the settings.

        Returns:
            List[NotifySink]: The sinks, none without settings.
        """
        sinks: List[NotifySink] = []
        for setting in self.config.sinks if self.config else []:
            match setting.kind:
                case NotifySinkKind.COMMAND:
                    sinks.append(CommandSink(setting))
                case NotifySinkKind.WEBHOOK:
                    sinks.append(WebhookSink(setting))
        self.logger.debug("Built %d sinks.", len(sinks))
        return sinks

    async def _deliver(self, notification: Notification, sinks: List[NotifySink]) -> bool:
        """Deliver one notification to some sinks, trying each even when another fails.

        Args:
            notification (Notification): What to tell.
            sinks (List[NotifySink]): The sinks that accept its event.

        Returns:
            bool: Whether no sink failed.
        """
        delivered = True
        for sink in sinks:
            try:
                await sink.deliver(notification)
            except SENotifySinkFailedError as error:
                self.logger.warning("A sink failed for the notification %s: %s", notification.id, error)
                delivered = False
        self.logger.debug("Tried %d sinks for the notification %s.", len(sinks), notification.id)
        return delivered

    ############################
    # Publicly Exposed Methods #
    ############################

    async def send(self, notification: Notification) -> List[str]:
        """Retry the failed notifications, then tell this one unless it was already dealt with.

        Args:
            notification (Notification): What to tell.

        Returns:
            List[str]: The ids told to at least one sink by this call, none without settings or sinks.

        Notes:
            - **An unreadable ledger sends nothing,** since a moment could be told twice.
        """
        if self.config is None or not self.sinks:
            self.logger.debug("No sink is set, so the notification %s is not sent.", notification.id)
            return []
        try:
            ledger = self.ledger.read()
        except SENotifyLedgerUnreadableError as error:
            self.logger.warning("Nothing is sent: %s", error)
            return []
        sent, dropped = list(ledger.sent), list(ledger.dropped)
        retry: List[Notification] = []
        delivered: List[str] = []
        pending = list(ledger.retry)
        if not ledger.knows(notification.id):
            pending.append(notification)
        else:
            self.logger.debug("The notification %s was already dealt with.", notification.id)
        for position, item in enumerate(pending):
            sinks = [sink for sink in self.sinks if sink.accepts(item.event)]
            if await self._deliver(item, sinks):
                sent.append(item.id)
                delivered.extend([item.id] if sinks else [])
            elif position < len(ledger.retry):
                self.logger.warning("Dropped the notification %s, which failed twice.", item.id)
                dropped.append(item.id)
            else:
                retry.append(item)
        try:
            self.ledger.write(NotifyLedger(sent=sent, dropped=dropped, retry=retry))
        except OSError as error:
            self.logger.warning("Cannot write the ledger of notifications: %s.", type(error).__name__)
        self.logger.info("Sent %d notifications.", len(delivered))
        return delivered

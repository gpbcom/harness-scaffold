from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.engine.orchestrator.notify.notification.notification import NotificationBuilder
from hscaffold.engine.orchestrator.notify.notify import Notifier
from hscaffold.model.core.config.orchestrator.notify.config import OrchestratorNotifyConfig
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.module.board.watch.watch import PullRequestWatch


class RoundNotices:
    """Tells the person the moments of a fix round that need them.

    Attributes:
        project (str): The name of the project.
        notifier (Notifier): Sends each notification once.
        builder (NotificationBuilder): Builds the notifications.
        logger (Logger): Logger of the notices.

    Notes:
        - No comment text, title or body goes into a notification.
    """

    def __init__(
        self,
        root: Path,
        project: str,
        config: Optional[OrchestratorNotifyConfig] = None,
        notifier: Optional[Notifier] = None,
        builder: Optional[NotificationBuilder] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the notices.

        Args:
            root (Path): The checkout whose git folder holds the ledger.
            project (str): The name of the project.
            config (Optional[OrchestratorNotifyConfig]): The settings, ``None`` when the key is absent.
            notifier (Optional[Notifier]): Sends the notifications, one of ``config`` when ``None``.
            builder (Optional[NotificationBuilder]): Builds them, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.project = project
        self.notifier = notifier if notifier else Notifier(root, config)
        self.builder = builder if builder else NotificationBuilder()

    ############################
    # Internal Helpers Methods #
    ############################

    async def _send(self, event: NotifyEvent, watch: PullRequestWatch, moment: str) -> List[str]:
        """Send the notification of one moment of a pull request.

        Args:
            event (NotifyEvent): The moment that needs the person.
            watch (PullRequestWatch): The watched pull request.
            moment (str): What tells this moment from another of the same event.

        Returns:
            List[str]: The ids sent, none when the moment was already told.
        """
        notification = self.builder.build(
            event,
            self.project,
            ticket=watch.ticket,
            pull_request=watch.number,
            address=watch.url,
            moment=moment,
        )
        sent = await self.notifier.send(notification)
        self.logger.info(
            "Told the event %s of pull request %d in %d notifications.", event.value, watch.number, len(sent)
        )
        return sent

    ############################
    # Publicly Exposed Methods #
    ############################

    async def fix_to_review(self, watch: PullRequestWatch) -> List[str]:
        """Tell that the fix of the current round waits for review, once for each round.

        Args:
            watch (PullRequestWatch): The watched pull request.

        Returns:
            List[str]: The ids sent, none when the pull request has no round.
        """
        if watch.round is None:
            self.logger.debug("The pull request %d has no fix round to review.", watch.number)
            return []
        return await self._send(NotifyEvent.FIX_TO_REVIEW, watch, watch.round.id)

    async def fix_pushed(self, watch: PullRequestWatch, commit: str) -> List[str]:
        """Tell that a fix was pushed, once for each commit.

        Args:
            watch (PullRequestWatch): The watched pull request.
            commit (str): The commit that holds the fix.

        Returns:
            List[str]: The ids sent, none when the commit was already told.
        """
        self.logger.debug("A fix of the pull request %d was pushed.", watch.number)
        return await self._send(NotifyEvent.FIX_PUSHED, watch, commit)

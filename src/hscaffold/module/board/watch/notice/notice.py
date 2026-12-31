from __future__ import annotations

# Standard library imports
from datetime import datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.engine.orchestrator.notify.notification.notification import NotificationBuilder
from hscaffold.engine.orchestrator.notify.notify import Notifier
from hscaffold.model.core.config.orchestrator.notify.config import OrchestratorNotifyConfig
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.engine.orchestrator.notify.notification.notification import Notification
from hscaffold.model.extension.adapter.git.enums import CheckState
from hscaffold.model.module.board.watch.comment.comment import WatchedComment
from hscaffold.model.module.board.watch.watch import PullRequestWatch


class WatchNotices:
    """Tells the person the moments of the watch of pull requests that need them.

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

    def _of_watch(self, event: NotifyEvent, watch: PullRequestWatch, moment: str) -> Notification:
        """Build the notification of one moment of a pull request.

        Args:
            event (NotifyEvent): The moment that needs the person.
            watch (PullRequestWatch): The watched pull request.
            moment (str): What tells this moment from another of the same event.

        Returns:
            Notification: The notification.
        """
        self.logger.debug("A moment of the event %s on the pull request %d.", event.value, watch.number)
        return self.builder.build(
            event,
            self.project,
            ticket=watch.ticket,
            pull_request=watch.number,
            address=watch.url,
            moment=moment,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    async def plan_waiting(self, watch: PullRequestWatch) -> List[str]:
        """Tell that the plan of the current fix round waits for approval.

        Args:
            watch (PullRequestWatch): The watched pull request.

        Returns:
            List[str]: The ids sent, none when the pull request has no round.
        """
        if watch.round is None:
            self.logger.debug("The pull request %d has no fix round to approve.", watch.number)
            return []
        notification = self._of_watch(NotifyEvent.FIX_PLAN_TO_APPROVE, watch, watch.round.id)
        sent = await self.notifier.send(notification)
        self.logger.info("Told the fix plan of the round %s in %d notifications.", watch.round.id, len(sent))
        return sent

    async def checks_failing(self, watch: PullRequestWatch) -> List[str]:
        """Tell that the checks of a pull request fail, once for each head commit.

        Args:
            watch (PullRequestWatch): The watched pull request.

        Returns:
            List[str]: The ids sent, none when the checks did not fail.
        """
        if watch.checks != CheckState.FAILURE:
            self.logger.debug("The checks of the pull request %d did not fail.", watch.number)
            return []
        notification = self._of_watch(NotifyEvent.CHECKS_FAILED, watch, watch.head_sha or "")
        sent = await self.notifier.send(notification)
        self.logger.info("Told the failed checks of pull request %d in %d notifications.", watch.number, len(sent))
        return sent

    async def comments_reported(self, watch: PullRequestWatch, comments: Sequence[WatchedComment]) -> List[str]:
        """Tell that comments are reported, once for each set of comments and bodies.

        Args:
            watch (PullRequestWatch): The watched pull request.
            comments (Sequence[WatchedComment]): The reported comments.

        Returns:
            List[str]: The ids sent, none when there is no comment.
        """
        if not comments:
            self.logger.debug("The pull request %d has no reported comment.", watch.number)
            return []
        moment = ",".join(sorted(f"{comment.id}:{comment.body_sha}" for comment in comments))
        sent = await self.notifier.send(self._of_watch(NotifyEvent.COMMENTS_REPORTED, watch, moment))
        self.logger.info("Told the comments of pull request %d in %d notifications.", watch.number, len(sent))
        return sent

    async def host_unreachable(self, read_at: datetime) -> List[str]:
        """Tell that the Git host could not be read, at most once an hour.

        Args:
            read_at (datetime): When the read failed.

        Returns:
            List[str]: The ids sent.

        Notes:
            - No event is of the host, so it is told as a failed run.
        """
        notification = self.builder.build(NotifyEvent.RUN_FAILED, self.project, moment=f"{read_at:%Y-%m-%dT%H}")
        sent = await self.notifier.send(notification)
        self.logger.info("Told the unreadable host in %d notifications.", len(sent))
        return sent

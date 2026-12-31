from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.orchestrator.notify.notification.notification import NotificationBuilder
from hscaffold.engine.orchestrator.notify.notify import Notifier
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException
from hscaffold.model.core.config.orchestrator.notify.config import OrchestratorNotifyConfig
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.extension.adapter.ai.desktop.desktop import DesktopProfile


class TicketMomentNotifier:
    """Sends the moments of the ticket flow through the sinks of ``orchestrator.notify``.

    Attributes:
        CONFIG_FILE (ClassVar[str]): The configuration file, in the project root.
        root (Path): The project root.
        logger (Logger): Logger of the notifier.

    Notes:
        - **With no ``orchestrator.notify``, nothing is started, written or sent** (D47).
        - No session or thread of any AI coding tool is created.
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the notifier.

        Args:
            root (Path): The project root.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _settings(self) -> Optional[OrchestratorNotifyConfig]:
        """Read the notification settings of the project.

        Returns:
            Optional[OrchestratorNotifyConfig]: The settings, ``None`` when there are none or the file cannot be used.
        """
        path = self.root / self.CONFIG_FILE
        if not path.is_file():
            self.logger.debug("There is no %s, so nothing is sent.", self.CONFIG_FILE)
            return None
        try:
            config = HarnessConfigFile().load(path)
        except (SEHarnessFileError, SEInvalidHarnessConfigException) as error:
            self.logger.warning("Nothing is sent, %s cannot be used: %s.", self.CONFIG_FILE, type(error).__name__)
            return None
        return config.orchestrator.notify if config.orchestrator else None

    ############################
    # Publicly Exposed Methods #
    ############################

    async def notify(
        self,
        event: NotifyEvent,
        ticket: str,
        profile: Optional[DesktopProfile] = None,
        pull_request: Optional[int] = None,
        address: Optional[str] = None,
        moment: str = "",
    ) -> List[str]:
        """Tell the person one moment of a ticket, when the project has sinks.

        Args:
            event (NotifyEvent): The moment that needs the person.
            ticket (str): The ticket's ID.
            profile (Optional[DesktopProfile]): The desktop side of the AI tool.
            pull_request (Optional[int]): The number of the pull request.
            address (Optional[str]): The address to open.
            moment (str): What tells this moment from another of the same event.

        Returns:
            List[str]: The ids told to at least one sink by this call.
        """
        settings = self._settings()
        if settings is None:
            self.logger.debug("The event %s of %s is not sent.", event.value, ticket)
            return []
        notification = NotificationBuilder().build(
            event,
            project=self.root.name,
            ticket=ticket,
            pull_request=pull_request,
            address=address,
            profile=profile,
            moment=moment,
        )
        return await Notifier(self.root, settings).send(notification)

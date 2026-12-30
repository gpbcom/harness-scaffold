from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from hscaffold.engine.orchestrator.notify.exception import SENotifySinkFailedError
from hscaffold.engine.orchestrator.notify.sink.command.run.factory.factory import CommandSinkRunFactory
from hscaffold.engine.orchestrator.notify.sink.sink import NotifySink
from hscaffold.model.core.config.orchestrator.notify.config import OrchestratorNotifyConfig
from hscaffold.model.core.config.orchestrator.notify.sink.config import NotifySinkConfig
from hscaffold.model.engine.orchestrator.notify.notification.notification import Notification


class CommandSink(NotifySink):
    """A sink that tells the person by running the program of its config once.

    Attributes:
        config (NotifySinkConfig): The settings of the sink.
        timeout_s (float): The most the program is waited for, in seconds.
        logger (Logger): Logger of the sink.

    Notes:
        - ``{summary}``, ``{event}`` and ``{ticket}`` are replaced in each argument, and the notification follows
          as one JSON argument.
    """

    def __init__(
        self,
        config: NotifySinkConfig,
        timeout_s: float = OrchestratorNotifyConfig.TIMEOUT_S,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the sink.

        Args:
            config (NotifySinkConfig): The settings of a command sink.
            timeout_s (float): The most the program is waited for, in seconds.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(config)
        self.timeout_s = timeout_s
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _arguments(self, notification: Notification) -> List[str]:
        """Fill in the placeholders of the command and add the notification.

        Args:
            notification (Notification): What to tell.

        Returns:
            List[str]: The program and its arguments, the notification last.

        Notes:
            - The summary is replaced last, so that a placeholder written in it stays as it is.
        """
        arguments = [
            part.replace("{event}", notification.event.value)
            .replace("{ticket}", notification.ticket or "")
            .replace("{summary}", notification.summary)
            for part in self.config.command or []
        ]
        self.logger.debug("Built %d arguments for the command sink.", len(arguments) + 1)
        return [*arguments, notification.to_json()]

    ############################
    # Publicly Exposed Methods #
    ############################

    async def deliver(self, notification: Notification) -> None:
        """Run the program once with the notification.

        Args:
            notification (Notification): What to tell.

        Raises:
            SENotifySinkFailedError: If the program cannot be started, outlasts the timeout or fails.
        """
        run = CommandSinkRunFactory(self._arguments(notification), self.timeout_s).create()
        try:
            await run.execute()
        except (OSError, ValueError) as error:
            self.logger.error("The program of a command sink cannot be started: %s.", type(error).__name__)
            raise SENotifySinkFailedError(
                f"The program of a command sink cannot be started ({type(error).__name__}).",  # noqa: E501
                "Check the command of the sink in orchestrator.notify.",
            ) from error
        if run.timed_out:
            self.logger.error("The program of a command sink did not end in %s s.", self.timeout_s)
            raise SENotifySinkFailedError(
                f"The program of a command sink did not end in {self.timeout_s} s.",  # noqa: E501
                "Make the program of the sink end sooner.",
            )
        if run.exit_code != 0:
            self.logger.error("The program of a command sink ended with exit code %s.", run.exit_code)
            raise SENotifySinkFailedError(
                f"The program of a command sink ended with exit code {run.exit_code}.",  # noqa: E501
                "Run the command of the sink by hand to see why it fails.",
            )
        self.logger.info("Told a command sink, exit code %d.", run.exit_code)

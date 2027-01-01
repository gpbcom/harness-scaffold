from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional, Tuple
from urllib.parse import urlsplit

# First-party imports
from hscaffold.core.credential.exception import SECredentialKeyringError, SECredentialMissingError
from hscaffold.core.credential.store import CredentialStore
from hscaffold.core.http.exception import SEHttpUnreachable
from hscaffold.core.http.exchange.factory.factory import HttpExchangeFactory
from hscaffold.engine.orchestrator.notify.exception import SENotifySinkFailedError
from hscaffold.engine.orchestrator.notify.sink.sink import NotifySink
from hscaffold.model.core.config.orchestrator.notify.config import OrchestratorNotifyConfig
from hscaffold.model.core.config.orchestrator.notify.sink.config import NotifySinkConfig
from hscaffold.model.core.http.request.exception import SEInvalidHttpRequestException
from hscaffold.model.engine.orchestrator.notify.notification.notification import Notification


class WebhookSink(NotifySink):
    """A sink that tells the person by posting JSON to the address its keyring entry holds.

    Attributes:
        ALLOWED_SCHEMES (ClassVar[Tuple[str, ...]]): The schemes an address may have.
        config (NotifySinkConfig): The settings of the sink.
        store (CredentialStore): The store that reads the address.
        timeout_s (float): The most the server is waited for, in seconds.
        logger (Logger): Logger of the sink.

    Notes:
        - **The address is a secret: it is never logged nor put in an error, and no cause that may quote it is
          kept.**
        - A redirect is not followed: its status is a failed delivery.
    """

    ALLOWED_SCHEMES: ClassVar[Tuple[str, ...]] = ("http", "https")

    def __init__(
        self,
        config: NotifySinkConfig,
        store: Optional[CredentialStore] = None,
        timeout_s: float = OrchestratorNotifyConfig.TIMEOUT_S,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the sink.

        Args:
            config (NotifySinkConfig): The settings of a webhook sink.
            store (Optional[CredentialStore]): The store that reads the address, a default one when ``None``.
            timeout_s (float): The most the server is waited for, in seconds.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(config)
        self.store = store if store else CredentialStore()
        self.timeout_s = timeout_s
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _failure(self, problem: str) -> SENotifySinkFailedError:
        """Build the error of a delivery that failed.

        Args:
            problem (str): What went wrong, without the address.

        Returns:
            SENotifySinkFailedError: The error to raise.
        """
        self.logger.debug("Building the error of the webhook sink %s.", self.config.url_key)
        return SENotifySinkFailedError(
            f"The webhook sink {self.config.url_key} failed: {problem}.",  # noqa: E501
            "Check the address the keyring entry holds and the server behind it.",
        )

    async def _post(self, address: str, body: bytes) -> None:
        """Post one body to the address.

        Args:
            address (str): The address, of an allowed scheme.
            body (bytes): The JSON to post.

        Raises:
            SEHttpUnreachable: If the server gives no answer, or is slower than the timeout.
            SEInvalidHttpRequestException: If the request is refused.
            SENotifySinkFailedError: If the status of the answer is 300 or more.

        Notes:
            - A redirect is not followed. The proxy settings of the environment apply.
        """
        headers = {"Content-Type": "application/json"}
        exchange = HttpExchangeFactory("post", address, headers, body, self.timeout_s, trust_env=True).create()
        await exchange.execute()
        self.logger.debug("The webhook sink %s answered %d.", self.config.url_key, exchange.status)
        if exchange.status >= 300:
            self.logger.error("The webhook sink %s answered %d.", self.config.url_key, exchange.status)
            raise self._failure(f"the server answered {exchange.status}")

    ############################
    # Publicly Exposed Methods #
    ############################

    async def deliver(self, notification: Notification) -> None:
        """Post the notification as JSON to the address of the keyring entry.

        Args:
            notification (Notification): What to tell.

        Raises:
            SENotifySinkFailedError: If the address cannot be read or is not allowed, or the post fails.
        """
        key = str(self.config.url_key)
        try:
            address = self.store.read_entry(key)
        except (SECredentialMissingError, SECredentialKeyringError) as error:
            self.logger.error("No address for the webhook sink %s: %s.", key, type(error).__name__)
            raise self._failure(type(error).__name__) from error
        try:
            if urlsplit(address).scheme not in self.ALLOWED_SCHEMES:
                self.logger.error("The webhook sink %s has an address of a scheme that is not allowed.", key)
                raise self._failure("its address is not an http or https URL")
            await self._post(address, notification.to_json().encode("utf-8"))
        except (SEHttpUnreachable, SEInvalidHttpRequestException, ValueError) as error:
            self.logger.error("The webhook sink %s cannot post: %s.", key, type(error).__name__)
            raise self._failure(type(error).__name__) from None
        self.logger.info("Told the webhook sink %s.", key)

from __future__ import annotations

# Standard library imports
import asyncio
from http.client import HTTPException
from logging import Logger, getLogger
from typing import ClassVar, Optional, Tuple
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

# First-party imports
from hscaffold.core.credential.exception import SECredentialKeyringError, SECredentialMissingError
from hscaffold.core.credential.store import CredentialStore
from hscaffold.engine.orchestrator.notify.exception import SENotifySinkFailedError
from hscaffold.engine.orchestrator.notify.sink.sink import NotifySink
from hscaffold.model.core.config.orchestrator.notify.config import OrchestratorNotifyConfig
from hscaffold.model.core.config.orchestrator.notify.sink.config import NotifySinkConfig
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

    def _post(self, address: str, body: bytes) -> None:
        """Post one body to the address.

        Args:
            address (str): The address, of an allowed scheme.
            body (bytes): The JSON to post.

        Raises:
            OSError: If the server cannot be reached, is too slow or answers a status of 400 or more.
            HTTPException: If the address or the answer is not valid HTTP.
            ValueError: If the address cannot be read.
        """
        request = Request(address, data=body, headers={"Content-Type": "application/json"}, method="POST")
        with urlopen(request, timeout=self.timeout_s) as response:
            self.logger.debug("The webhook sink %s answered %d.", self.config.url_key, response.status)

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
            await asyncio.to_thread(self._post, address, notification.to_json().encode("utf-8"))
        except (OSError, HTTPException, ValueError) as error:
            self.logger.error("The webhook sink %s cannot post: %s.", key, type(error).__name__)
            raise self._failure(type(error).__name__) from None
        self.logger.info("Told the webhook sink %s.", key)

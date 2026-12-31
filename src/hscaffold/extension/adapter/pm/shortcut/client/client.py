from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.http.pm import ProjectToolClient
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
)


class ShortcutRestClient(ProjectToolClient):
    """Talk HTTP to the REST API v3 of Shortcut, with retries and the token from the credential store.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id the errors name.
        SERVICE (ClassVar[str]): The name of the tool, as a person reads it.
        CREDENTIAL (ClassVar[CredentialName]): The credential the token is read from.
        ENDPOINT (ClassVar[str]): The address of the API.
        TOKEN_HEADER (ClassVar[str]): The header that carries the token.
        RETRY_WAIT_S (ClassVar[float]): The default wait before a request is sent again, in seconds.
        CREDENTIAL_CAUSE (ClassVar[str]): The cause of a missing token.
        CREDENTIAL_ACTION (ClassVar[str]): The sentence that says how to store the token.
        UNREACHABLE_CAUSE (ClassVar[str]): The cause of a request with no answer.
        UNREACHABLE_ACTION (ClassVar[str]): What a person does about a request with no answer.
        RATE_CAUSE (ClassVar[str]): The cause of a rate limit that outlasts the retries.
        RATE_ACTION (ClassVar[str]): What a person does about a rate limit.
        NOT_JSON_CAUSE (ClassVar[str]): The cause of an answer that is not JSON.
        NOT_JSON_ACTION (ClassVar[str]): What a person does about an answer that is not JSON.
        logger (Logger): Logger of the client.

    Notes:
        - **The token is never logged, returned or put in an error, and the headers are never logged.**
    """

    ADAPTER_ID: ClassVar[str] = "shortcut"
    SERVICE: ClassVar[str] = "Shortcut"
    CREDENTIAL: ClassVar[CredentialName] = CredentialName.SHORTCUT
    ENDPOINT: ClassVar[str] = "https://api.app.shortcut.com/api/v3"
    TOKEN_HEADER: ClassVar[str] = "Shortcut-Token"
    RETRY_WAIT_S: ClassVar[float] = 2.0
    CREDENTIAL_CAUSE: ClassVar[str] = "No Shortcut token is available for {operation}."
    CREDENTIAL_ACTION: ClassVar[str] = "Set the {variable} variable, or run 'hscaffold credentials set {credential}'."
    UNREACHABLE_CAUSE: ClassVar[str] = "Shortcut cannot be reached for {operation} ({problem})."
    UNREACHABLE_ACTION: ClassVar[str] = "Check the network and the address of Shortcut."
    RATE_CAUSE: ClassVar[str] = "Shortcut rate-limited {operation} on every one of {requests} requests."
    RATE_ACTION: ClassVar[str] = "Wait a minute, then run the command again."
    NOT_JSON_CAUSE: ClassVar[str] = (
        "Shortcut answered {operation} with HTTP status {status} and a body that is not JSON."
    )
    NOT_JSON_ACTION: ClassVar[str] = "Check the address of Shortcut."

    def __init__(
        self,
        endpoint: Optional[str] = None,
        store: Optional[CredentialStore] = None,
        retry_wait_s: Optional[float] = None,
        timeout_s: Optional[float] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the client, which makes no call and reads no credential.

        Args:
            endpoint (Optional[str]): The address of the API, ``ENDPOINT`` when ``None``.
            store (Optional[CredentialStore]): The credential store, a default one when ``None``.
            retry_wait_s (Optional[float]): The wait before a retry in seconds, ``RETRY_WAIT_S`` when ``None``.
            timeout_s (Optional[float]): The timeout of a request in seconds, ``TIMEOUT_S`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(
            endpoint if endpoint is not None else self.ENDPOINT, store, timeout_s, retry_wait_s=retry_wait_s
        )
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _wait_s(self, status: int, headers: Dict[str, str], raw: bytes, retries: int) -> Optional[float]:
        """Return the same wait before each retry, as Shortcut names none.

        Args:
            status (int): The HTTP status.
            headers (Dict[str, str]): The headers of the answer, with lower-case names.
            raw (bytes): The body of the answer.
            retries (int): The number of retries already made.

        Returns:
            Optional[float]: The wait in seconds after a rate limit, ``None`` for any other answer.
        """
        return self.retry_wait_s if status == 429 else None

    ############################
    # Publicly Exposed Methods #
    ############################

    async def request(
        self, operation: str, method: str, path: str, body: Optional[Dict[str, JsonValue]] = None
    ) -> JsonValue:
        """Send one request to Shortcut, sending it again when it is rate-limited.

        Args:
            operation (str): The operation of the adapter interface that the errors name.
            method (str): ``GET``, ``POST`` or ``PUT``.
            path (str): The path, starting with ``/``, appended to the endpoint.
            body (Optional[Dict[str, JsonValue]]): The JSON body, if any.

        Returns:
            JsonValue: The parsed JSON answer, ``None`` for an empty body.

        Raises:
            SEProjectToolUnauthorizedError: If the token is missing or refused.
            SEProjectToolRefusedError: If Shortcut refuses the call or answers with something that is not JSON.
        """
        headers = {
            self.TOKEN_HEADER: self._token(operation),
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        data = json.dumps(body).encode("utf-8") if body is not None else None
        self.logger.debug("Shortcut %s %s for %s.", method, path, operation)
        status, _, raw = await self._send_async(operation, method, self.address + path, headers, data)
        if status < 400:
            return self._decoded(operation, status, raw)
        if status in (401, 403):
            raise self._unsupported(
                SEProjectToolUnauthorizedError,
                operation,
                f"Shortcut refused the token for {operation} with HTTP status {status}.",
                self._text(self.CREDENTIAL_ACTION, operation),
            )
        answer = self._loaded(raw)
        message = answer.get("message") if isinstance(answer, dict) else None
        reason = message if isinstance(message, str) else f"HTTP status {status}."
        raise self._unsupported(
            SEProjectToolRefusedError,
            operation,
            f"Shortcut refused {operation}: {reason}",
            "Check the request and the workspace settings.",
        )

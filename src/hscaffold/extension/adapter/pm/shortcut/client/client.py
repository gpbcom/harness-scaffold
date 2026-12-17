from __future__ import annotations

# Standard library imports
import json
import time
import urllib.request
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional, Tuple, Type
from urllib.error import HTTPError

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.exception import SECredentialKeyringError, SECredentialMissingError
from hscaffold.core.credential.store import CredentialStore
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)


class ShortcutRestClient:
    """Talk HTTP to the REST API v3 of Shortcut, with retries and the token from the credential store.

    Attributes:
        ENDPOINT (ClassVar[str]): The address of the API.
        TOKEN_HEADER (ClassVar[str]): The header that carries the token.
        ADAPTER_ID (ClassVar[str]): The id the errors name.
        RETRY_COUNT (ClassVar[int]): The number of times a rate-limited request is sent again.
        RETRY_WAIT_S (ClassVar[float]): The default wait before a request is sent again, in seconds.
        TIMEOUT_S (ClassVar[float]): The default timeout of one request, in seconds.
        CREDENTIAL_ACTION (ClassVar[str]): The sentence that says how to store the token.
        endpoint (str): The address of the API, without a trailing slash.
        store (CredentialStore): The store the token is read from.
        retry_wait_s (float): The wait before a request is sent again, in seconds.
        timeout_s (float): The timeout of one request, in seconds.
        token (Optional[str]): The token, read at the first request and kept in memory.
        logger (Logger): Logger of the client.

    Notes:
        - **The token is never logged, returned or put in an error, and the headers are never logged.**
    """

    ENDPOINT: ClassVar[str] = "https://api.app.shortcut.com/api/v3"
    TOKEN_HEADER: ClassVar[str] = "Shortcut-Token"
    ADAPTER_ID: ClassVar[str] = "shortcut"
    RETRY_COUNT: ClassVar[int] = 3
    RETRY_WAIT_S: ClassVar[float] = 2.0
    TIMEOUT_S: ClassVar[float] = 30.0
    CREDENTIAL_ACTION: ClassVar[str] = (
        "Set the HSCAFFOLD_SHORTCUT_TOKEN variable, or run 'hscaffold credentials set shortcut'."
    )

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
        self.endpoint = (endpoint if endpoint is not None else self.ENDPOINT).rstrip("/")
        self.store = store if store is not None else CredentialStore()
        self.retry_wait_s = retry_wait_s if retry_wait_s is not None else self.RETRY_WAIT_S
        self.timeout_s = timeout_s if timeout_s is not None else self.TIMEOUT_S
        self.token: Optional[str] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _error(
        self, error_type: Type[SEProjectToolError], operation: str, cause: str, action: str
    ) -> SEProjectToolError:
        """Build an error that names the adapter and the operation, for ``raise self._error(...)``.

        Args:
            error_type (Type[SEProjectToolError]): The class of the error.
            operation (str): The operation that failed.
            cause (str): The sentence that names what went wrong.
            action (str): The sentence that says what to do next.

        Returns:
            SEProjectToolError: The error, to raise.
        """
        return error_type(self.ADAPTER_ID, operation, cause, action)

    def _token(self, operation: str) -> str:
        """Return the token, reading it from the store the first time.

        Args:
            operation (str): The operation that needs it.

        Returns:
            str: The token.

        Raises:
            SEProjectToolUnauthorizedError: If the store holds no token or its keyring fails.
        """
        if self.token is None:
            self.logger.debug("Reading the Shortcut token for %s.", operation)
            try:
                self.token = self.store.read_token(CredentialName.SHORTCUT).secret()
            except (SECredentialMissingError, SECredentialKeyringError) as error:
                self.logger.error("No Shortcut token is available for %s.", operation)
                raise self._error(
                    SEProjectToolUnauthorizedError,
                    operation,
                    f"No Shortcut token is available for {operation}.",
                    self.CREDENTIAL_ACTION,
                ) from error
        return self.token

    def _message(self, text: str, status: int) -> str:
        """Return the message of an error answer, or its HTTP status.

        Args:
            text (str): The body of the answer.
            status (int): The HTTP status.

        Returns:
            str: The ``message`` of the answer, or the status when it has none.
        """
        try:
            answer = json.loads(text)
        except ValueError:
            self.logger.debug("The answer of status %d is not JSON.", status)
            answer = None
        if isinstance(answer, dict) and isinstance(answer.get("message"), str):
            return str(answer["message"])
        return f"HTTP status {status}."

    def _send(self, operation: str, method: str, path: str, body: Optional[Dict[str, JsonValue]]) -> Tuple[int, str]:
        """Send one request.

        Args:
            operation (str): The operation the errors name.
            method (str): The HTTP method.
            path (str): The path, appended to the endpoint.
            body (Optional[Dict[str, JsonValue]]): The JSON body, if any.

        Returns:
            Tuple[int, str]: The HTTP status and the body of the answer.

        Raises:
            SEProjectToolUnreachableError: If there is no connection, no DNS or a timeout.
        """
        data = json.dumps(body).encode("utf-8") if body is not None else None
        headers = {
            self.TOKEN_HEADER: self._token(operation),
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        message = urllib.request.Request(self.endpoint + path, data=data, headers=headers, method=method)
        self.logger.debug("Sending %s %s.", method, path)
        try:
            with urllib.request.urlopen(message, timeout=self.timeout_s) as answer:
                return answer.status, answer.read().decode("utf-8")
        except HTTPError as error:
            with error:
                return error.code, error.read().decode("utf-8", errors="replace")
        except OSError as error:
            self.logger.error("Shortcut cannot be reached for %s: %s.", operation, type(error).__name__)
            raise self._error(
                SEProjectToolUnreachableError,
                operation,
                f"Shortcut cannot be reached for {operation} ({type(error).__name__}).",
                "Check the network and the address of Shortcut.",
            ) from error

    def _parse(self, operation: str, status: int, text: str) -> JsonValue:
        """Parse the body of a successful answer.

        Args:
            operation (str): The operation the errors name.
            status (int): The HTTP status.
            text (str): The body of the answer.

        Returns:
            JsonValue: The parsed JSON, ``None`` for an empty body.

        Raises:
            SEProjectToolRefusedError: If the body is not JSON.
        """
        if not text.strip():
            self.logger.debug("Empty answer of status %d for %s.", status, operation)
            return None
        try:
            parsed: JsonValue = json.loads(text)
        except ValueError as error:
            self.logger.error("Shortcut answered %s with HTTP status %d and no JSON.", operation, status)
            raise self._error(
                SEProjectToolRefusedError,
                operation,
                f"Shortcut answered {operation} with HTTP status {status} and a body that is not JSON.",
                "Check the address of Shortcut.",
            ) from error
        return parsed

    ############################
    # Publicly Exposed Methods #
    ############################

    def request(self, operation: str, method: str, path: str, body: Optional[Dict[str, JsonValue]] = None) -> JsonValue:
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
            SEProjectToolRateLimitedError: If every attempt is rate-limited.
            SEProjectToolRefusedError: If Shortcut refuses the call or answers with something that is not JSON.
            SEProjectToolUnreachableError: If there is no connection, no DNS or a timeout.
        """
        attempt = 0
        while True:
            status, text = self._send(operation, method, path, body)
            if status < 400:
                return self._parse(operation, status, text)
            if status in (401, 403):
                self.logger.error("Shortcut refused the token for %s with HTTP status %d.", operation, status)
                raise self._error(
                    SEProjectToolUnauthorizedError,
                    operation,
                    f"Shortcut refused the token for {operation} with HTTP status {status}.",
                    self.CREDENTIAL_ACTION,
                )
            if status != 429:
                reason = self._message(text, status)
                self.logger.error("Shortcut refused %s: %s", operation, reason)
                raise self._error(
                    SEProjectToolRefusedError,
                    operation,
                    f"Shortcut refused {operation}: {reason}",
                    "Check the request and the workspace settings.",
                )
            if attempt >= self.RETRY_COUNT:
                self.logger.error("Shortcut rate-limited %s on every request.", operation)
                raise self._error(
                    SEProjectToolRateLimitedError,
                    operation,
                    f"Shortcut rate-limited {operation} on every one of {attempt + 1} requests.",
                    "Wait a minute, then run the command again.",
                )
            attempt += 1
            self.logger.warning("Rate-limited on %s %s, retry %d of %d.", method, path, attempt, self.RETRY_COUNT)
            time.sleep(self.retry_wait_s)

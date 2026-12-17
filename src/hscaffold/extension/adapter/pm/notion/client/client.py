from __future__ import annotations

# Standard library imports
import json
import time
import urllib.error
import urllib.request
from http.client import HTTPException
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.exception import SECredentialKeyringError, SECredentialMissingError
from hscaffold.core.credential.store import CredentialStore
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)


class NotionClient:
    """Sends calls to the Notion API with the token of the credential store.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter, named by every error.
        API_URL (ClassVar[str]): The address of the Notion API.
        API_VERSION (ClassVar[str]): The version of the Notion API sent in every call.
        CREDENTIAL (ClassVar[CredentialName]): The credential holding the token.
        SET_COMMAND (ClassVar[str]): The command that stores the token.
        RETRIES_MAX (ClassVar[int]): The retries after a 429 or a 5xx answer.
        RETRY_WAIT_S_MAX (ClassVar[float]): The longest wait between two attempts, in seconds.
        RETRY_WAIT_DEFAULT_S (ClassVar[float]): The wait when the answer has no usable ``Retry-After``, in seconds.
        TIMEOUT_S (ClassVar[float]): The timeout of one call, in seconds.
        api_url (str): The address of the API, with no trailing slash.
        credentials (CredentialStore): The store the token is read from at each call.
        timeout_s (float): The timeout of one call, in seconds.
        logger (Logger): Logger of the client.

    Notes:
        - **The token is read at each call and never kept: no field, error or log line holds it.**
    """

    ADAPTER_ID: ClassVar[str] = "notion"
    API_URL: ClassVar[str] = "https://api.notion.com"
    API_VERSION: ClassVar[str] = "2022-06-28"
    CREDENTIAL: ClassVar[CredentialName] = CredentialName.NOTION
    SET_COMMAND: ClassVar[str] = "hscaffold credentials set notion"
    RETRIES_MAX: ClassVar[int] = 3
    RETRY_WAIT_S_MAX: ClassVar[float] = 60.0
    RETRY_WAIT_DEFAULT_S: ClassVar[float] = 1.0
    TIMEOUT_S: ClassVar[float] = 30.0

    def __init__(
        self,
        api_url: Optional[str] = None,
        credentials: Optional[CredentialStore] = None,
        timeout_s: Optional[float] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the client.

        Args:
            api_url (Optional[str]): The address of the API, ``API_URL`` when ``None``.
            credentials (Optional[CredentialStore]): The store of the token, a default one when ``None``.
            timeout_s (Optional[float]): The timeout of one call in seconds, ``TIMEOUT_S`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.api_url: str = (api_url if api_url else self.API_URL).rstrip("/")
        self.credentials: CredentialStore = credentials if credentials else CredentialStore()
        self.timeout_s: float = timeout_s if timeout_s is not None else self.TIMEOUT_S
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unauthorised(self, operation: str, cause: str) -> SEProjectToolUnauthorizedError:
        """Build the error of a missing, unusable or refused token.

        Args:
            operation (str): The operation that failed.
            cause (str): The sentence that says what went wrong.

        Returns:
            SEProjectToolUnauthorizedError: The error to raise.
        """
        return SEProjectToolUnauthorizedError(
            self.ADAPTER_ID, operation, cause, f"Store the notion token with {self.SET_COMMAND}."
        )

    def _unreachable(self, operation: str, cause: str) -> SEProjectToolUnreachableError:
        """Build the error of an API that cannot be reached.

        Args:
            operation (str): The operation that failed.
            cause (str): The sentence that says what went wrong.

        Returns:
            SEProjectToolUnreachableError: The error to raise.
        """
        return SEProjectToolUnreachableError(
            self.ADAPTER_ID, operation, cause, "Check the network and the status of Notion, then run it again."
        )

    def _message(self, raw: bytes) -> str:
        """Read the ``message`` of an error body, defensively.

        Args:
            raw (bytes): The body of the answer.

        Returns:
            str: The message of Notion, or an empty string when there is none.
        """
        try:
            payload = json.loads(raw.decode("utf-8", errors="replace"))
        except ValueError:
            self.logger.debug("The error body is not JSON.")
            return ""
        message = payload.get("message") if isinstance(payload, dict) else None
        return message.strip() if isinstance(message, str) else ""

    def _wait_s(self, retry_after: Optional[str]) -> float:
        """Return how long to wait before the next attempt.

        Args:
            retry_after (Optional[str]): The ``Retry-After`` header, in seconds.

        Returns:
            float: The wait in seconds, at most ``RETRY_WAIT_S_MAX``.
        """
        wait_s = self.RETRY_WAIT_DEFAULT_S
        if retry_after is not None:
            try:
                wait_s = float(retry_after.strip())
            except ValueError:
                self.logger.debug("The Retry-After header is not a number of seconds.")
        return max(0.0, min(wait_s, self.RETRY_WAIT_S_MAX))

    def _token(self, operation: str) -> str:
        """Read the token from the store.

        Args:
            operation (str): The operation about to run.

        Returns:
            str: The token.

        Raises:
            SEProjectToolUnauthorizedError: If the store has no token or its keyring fails.
        """
        try:
            return self.credentials.read_token(self.CREDENTIAL).secret()
        except SECredentialMissingError as error:
            self.logger.error("Notion operation %r failed: unauthorised.", operation)
            raise self._unauthorised(operation, "The notion credential is not stored.") from error
        except SECredentialKeyringError as error:
            self.logger.error("Notion operation %r failed: unauthorised.", operation)
            raise self._unauthorised(operation, "The keyring cannot give the notion credential.") from error

    def _send(
        self, operation: str, method: str, path: str, data: Optional[bytes], token: str
    ) -> Tuple[int, bytes, Optional[str]]:
        """Send one call.

        Args:
            operation (str): The operation that runs.
            method (str): The HTTP method.
            path (str): The path of the call.
            data (Optional[bytes]): The encoded body.
            token (str): The token, used for the header only.

        Returns:
            Tuple[int, bytes, Optional[str]]: The status, the body and the ``Retry-After`` header.

        Raises:
            SEProjectToolUnreachableError: If the API cannot be reached.
        """
        headers = {
            "Authorization": f"Bearer {token}",
            "Notion-Version": self.API_VERSION,
            "Content-Type": "application/json",
        }
        call = urllib.request.Request(f"{self.api_url}{path}", data=data, headers=headers, method=method)
        try:
            try:
                with urllib.request.urlopen(call, timeout=self.timeout_s) as answer:  # noqa: S310
                    return int(answer.status), answer.read(), None
            except urllib.error.HTTPError as error:
                try:
                    return int(error.code), error.read(), error.headers.get("Retry-After")
                finally:
                    error.close()
        except (OSError, HTTPException) as error:
            self.logger.error("Notion operation %r failed: unreachable.", operation)
            raise self._unreachable(operation, f"Notion cannot be reached ({type(error).__name__}).") from error

    def _decode(self, operation: str, raw: bytes) -> Dict[str, JsonValue]:
        """Decode the JSON object of a successful answer.

        Args:
            operation (str): The operation that ran.
            raw (bytes): The body of the answer.

        Returns:
            Dict[str, JsonValue]: The decoded object.

        Raises:
            SEProjectToolUnreachableError: If the body is not a JSON object.
        """
        try:
            payload = json.loads(raw.decode("utf-8"))
        except ValueError as error:
            self.logger.error("Notion operation %r failed: unreachable.", operation)
            raise self._unreachable(operation, "Notion answered with a body that is not JSON.") from error
        if not isinstance(payload, dict):
            self.logger.error("Notion operation %r failed: unreachable.", operation)
            raise self._unreachable(operation, "Notion answered with a body that is not a JSON object.")
        return payload

    ############################
    # Publicly Exposed Methods #
    ############################

    def request(
        self, operation: str, method: str, path: str, body: Optional[Dict[str, JsonValue]] = None
    ) -> Dict[str, JsonValue]:
        """Send one call to Notion, waiting and retrying after a 429 or a 5xx answer.

        Args:
            operation (str): The operation, named by every error.
            method (str): The HTTP method.
            path (str): The path, starting with ``/v1/``.
            body (Optional[Dict[str, JsonValue]]): The JSON body, when there is one.

        Returns:
            Dict[str, JsonValue]: The decoded JSON object of the answer.

        Raises:
            SEProjectToolUnauthorizedError: If the token is missing or Notion answers 401 or 403.
            SEProjectToolRefusedError: If Notion answers another 4xx but 429.
            SEProjectToolRateLimitedError: If Notion still answers 429 after the retries.
            SEProjectToolUnreachableError: If Notion cannot be reached or still answers 5xx after the retries.
        """
        token = self._token(operation)
        data = json.dumps(body).encode("utf-8") if body is not None else None
        status = 0
        for attempt in range(self.RETRIES_MAX + 1):
            status, raw, retry_after = self._send(operation, method, path, data, token)
            if 200 <= status < 300:
                self.logger.debug("Notion answered %d to %s %s.", status, method, path)
                return self._decode(operation, raw)
            if status in (401, 403):
                self.logger.error("Notion operation %r failed: unauthorised.", operation)
                raise self._unauthorised(operation, f"Notion refused the notion credential with status {status}.")
            if status != 429 and status < 500:
                message = self._message(raw)
                cause = (
                    f"Notion refused the call with status {status}: {message}"
                    if message
                    else (f"Notion refused the call with status {status}.")
                )
                self.logger.error("Notion operation %r was refused with status %d.", operation, status)
                raise SEProjectToolRefusedError(
                    self.ADAPTER_ID, operation, cause, "Fix the request or the Notion setup, then run it again."
                )
            if attempt < self.RETRIES_MAX:
                wait_s = self._wait_s(retry_after)
                self.logger.warning(
                    "Notion answered %d to %s %s: waiting %.1f s before retry %d.",
                    status,
                    method,
                    path,
                    wait_s,
                    attempt + 1,
                )
                time.sleep(wait_s)
        if status == 429:
            self.logger.error(
                "Notion operation %r is still rate limited after %d retries.", operation, self.RETRIES_MAX
            )
            raise SEProjectToolRateLimitedError(
                self.ADAPTER_ID,
                operation,
                "Notion still answered 429 after the retries.",
                "Wait a few minutes, then run the command again.",
            )
        self.logger.error("Notion operation %r failed: unreachable.", operation)
        raise self._unreachable(operation, f"Notion still answered {status} after the retries.")

    def get(self, operation: str, path: str) -> Dict[str, JsonValue]:
        """Send a GET call.

        Args:
            operation (str): The operation, named by every error.
            path (str): The path, starting with ``/v1/``.

        Returns:
            Dict[str, JsonValue]: The decoded JSON object of the answer.
        """
        return self.request(operation, "GET", path)

    def post(self, operation: str, path: str, body: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Send a POST call.

        Args:
            operation (str): The operation, named by every error.
            path (str): The path, starting with ``/v1/``.
            body (Dict[str, JsonValue]): The JSON body.

        Returns:
            Dict[str, JsonValue]: The decoded JSON object of the answer.
        """
        return self.request(operation, "POST", path, body)

    def patch(self, operation: str, path: str, body: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Send a PATCH call.

        Args:
            operation (str): The operation, named by every error.
            path (str): The path, starting with ``/v1/``.
            body (Dict[str, JsonValue]): The JSON body.

        Returns:
            Dict[str, JsonValue]: The decoded JSON object of the answer.
        """
        return self.request(operation, "PATCH", path, body)

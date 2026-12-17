from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional, Tuple, Type

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.http.pm import ProjectToolClient
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)


class NotionClient(ProjectToolClient):
    """Sends calls to the Notion API with the token of the credential store.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter, named by every error.
        SERVICE (ClassVar[str]): The name of the tool, as a person reads it.
        CREDENTIAL (ClassVar[CredentialName]): The credential holding the token.
        API_URL (ClassVar[str]): The address of the Notion API.
        API_VERSION (ClassVar[str]): The version of the Notion API sent in every call.
        CREDENTIAL_ACTION (ClassVar[str]): The sentence that says how to store the token.
        UNREACHABLE_CAUSE (ClassVar[str]): The cause of a request with no answer.
        UNREACHABLE_ACTION (ClassVar[str]): What a person does about a request with no answer.
        RATE_CAUSE (ClassVar[str]): The cause of a rate limit that outlasts the retries.
        RATE_ACTION (ClassVar[str]): What a person does about a rate limit.
        logger (Logger): Logger of the client.

    Notes:
        - **The token is read at each call and never kept: no field, error or log line holds it.**
    """

    ADAPTER_ID: ClassVar[str] = "notion"
    SERVICE: ClassVar[str] = "Notion"
    CREDENTIAL: ClassVar[CredentialName] = CredentialName.NOTION
    API_URL: ClassVar[str] = "https://api.notion.com"
    API_VERSION: ClassVar[str] = "2022-06-28"
    CREDENTIAL_ACTION: ClassVar[str] = "Store the notion token with hscaffold credentials set {credential}."
    UNREACHABLE_CAUSE: ClassVar[str] = "Notion cannot be reached ({problem})."
    UNREACHABLE_ACTION: ClassVar[str] = "Check the network and the status of Notion, then run it again."
    RATE_CAUSE: ClassVar[str] = "Notion still answered 429 after the retries."
    RATE_ACTION: ClassVar[str] = "Wait a few minutes, then run the command again."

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
        super().__init__(api_url if api_url else self.API_URL, credentials, timeout_s)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _token(self, operation: str) -> str:
        """Return the token, read from the store at each call so that no field holds it.

        Args:
            operation (str): The operation that needs it.

        Returns:
            str: The token.
        """
        return self._secret(operation, self.CREDENTIAL)

    def _wait_s(self, status: int, headers: Dict[str, str], raw: bytes, retries: int) -> Optional[float]:
        """Return the wait after a rate limit or a failure of Notion itself.

        Args:
            status (int): The HTTP status.
            headers (Dict[str, str]): The headers of the answer, with lower-case names.
            raw (bytes): The body of the answer.
            retries (int): The number of retries already made.

        Returns:
            Optional[float]: The wait in seconds after a 429 or a 5xx, ``None`` for any other answer.
        """
        return self._asked_wait_s(headers, self.retry_wait_s) if status == 429 or status >= 500 else None

    def _exhausted(self, operation: str, status: int, retries: int) -> Tuple[Type[SEProjectToolError], str, str]:
        """Say which error ends a call that every retry left without an answer.

        Args:
            operation (str): The operation that failed.
            status (int): The HTTP status of the last answer.
            retries (int): The number of retries made.

        Returns:
            Tuple[Type[SEProjectToolError], str, str]: Unreachable after a 5xx, and rate-limited after a 429.
        """
        if status == 429:
            self.logger.debug("Notion still rate-limits %s.", operation)
            return super()._exhausted(operation, status, retries)
        cause = f"Notion still answered {status} after the retries."
        return SEProjectToolUnreachableError, cause, self.UNREACHABLE_ACTION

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
            SEProjectToolUnreachableError: If the answer is not a JSON object.
        """
        headers = {
            "Authorization": f"Bearer {self._token(operation)}",
            "Notion-Version": self.API_VERSION,
            "Content-Type": "application/json",
        }
        data = json.dumps(body).encode("utf-8") if body is not None else None
        self.logger.debug("Notion %s %s for %s.", method, path, operation)
        status, _, raw = self._send(operation, method, self.address + path, headers, data)
        answer = self._loaded(raw)
        if status in (401, 403):
            raise self._unsupported(
                SEProjectToolUnauthorizedError,
                operation,
                f"Notion refused the notion credential with status {status}.",
                self._text(self.CREDENTIAL_ACTION, operation),
            )
        if not 200 <= status < 300:
            found = answer.get("message") if isinstance(answer, dict) else None
            message = found.strip() if isinstance(found, str) else ""
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                f"Notion refused the call with status {status}" + (f": {message}" if message else "."),
                "Fix the request or the Notion setup, then run it again.",
            )
        if not isinstance(answer, dict):
            raise self._unsupported(
                SEProjectToolUnreachableError,
                operation,
                "Notion answered with a body that is not a JSON object.",
                self.UNREACHABLE_ACTION,
            )
        return answer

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

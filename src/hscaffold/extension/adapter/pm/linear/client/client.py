from __future__ import annotations

# Standard library imports
import json
import time
from http.client import HTTPException
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional, Tuple, Type
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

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


class LinearGraphqlClient:
    """Send GraphQL documents to Linear with the standard library, using the token of the credential store.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter, as the errors name it.
        ENDPOINT (ClassVar[str]): The GraphQL endpoint of Linear.
        API_KEY_PREFIX (ClassVar[str]): The start of a personal API key, sent as the header itself.
        RETRY_COUNT (ClassVar[int]): The most retries of one call after a rate limit.
        RETRY_WAIT_S (ClassVar[float]): The wait before a retry, in seconds.
        TIMEOUT_S (ClassVar[float]): The timeout of one request, in seconds.
        AUTH_CODES (ClassVar[Tuple[str, ...]]): The error codes of a refused credential.
        RATE_CODE (ClassVar[str]): The error code of a rate limit.
        UNAUTHORIZED_ACTION (ClassVar[str]): The action that sets the token.
        endpoint (str): The endpoint called.
        store (CredentialStore): The store the token is read from.
        retry_wait_s (float): The wait before a retry, in seconds.
        timeout_s (float): The timeout of one request, in seconds.
        token (Optional[str]): The token, read at the first call.
        logger (Logger): Logger of the class.

    Notes:
        - **The token is sent only in the ``Authorization`` header, and is never logged or quoted in an error.**
    """

    ADAPTER_ID: ClassVar[str] = "linear"
    ENDPOINT: ClassVar[str] = "https://api.linear.app/graphql"
    API_KEY_PREFIX: ClassVar[str] = "lin_api_"
    RETRY_COUNT: ClassVar[int] = 3
    RETRY_WAIT_S: ClassVar[float] = 2.0
    TIMEOUT_S: ClassVar[float] = 30.0
    AUTH_CODES: ClassVar[Tuple[str, ...]] = ("AUTHENTICATION_ERROR", "FORBIDDEN")
    RATE_CODE: ClassVar[str] = "RATELIMITED"
    UNAUTHORIZED_ACTION: ClassVar[str] = "Run hscaffold credentials set linear, or set HSCAFFOLD_LINEAR_TOKEN."

    def __init__(
        self,
        endpoint: Optional[str] = None,
        store: Optional[CredentialStore] = None,
        retry_wait_s: Optional[float] = None,
        timeout_s: Optional[float] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create one client, without any call and without reading a credential.

        Args:
            endpoint (Optional[str]): The endpoint, ``ENDPOINT`` when ``None``.
            store (Optional[CredentialStore]): The credential store, a default one when ``None``.
            retry_wait_s (Optional[float]): The wait before a retry, ``RETRY_WAIT_S`` when ``None``.
            timeout_s (Optional[float]): The timeout of a request, ``TIMEOUT_S`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.endpoint = endpoint if endpoint is not None else self.ENDPOINT
        self.store = store if store is not None else CredentialStore()
        self.retry_wait_s = retry_wait_s if retry_wait_s is not None else self.RETRY_WAIT_S
        self.timeout_s = timeout_s if timeout_s is not None else self.TIMEOUT_S
        self.token: Optional[str] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unsupported(
        self, error_type: Type[SEProjectToolError], operation: str, cause: str, action: str
    ) -> SEProjectToolError:
        """Log and build one project tool error.

        Args:
            error_type (Type[SEProjectToolError]): The ``SEProjectTool*Error`` class.
            operation (str): The operation that failed.
            cause (str): One sentence that names what went wrong.
            action (str): One sentence that says what to do next.

        Returns:
            SEProjectToolError: The error to raise.
        """
        self.logger.error("Linear operation %s failed: %s.", operation, error_type.__name__)
        return error_type(self.ADAPTER_ID, operation, cause, action)

    def _token(self, operation: str) -> str:
        """Read the token from the store, once.

        Args:
            operation (str): The operation that needs it.

        Returns:
            str: The token.

        Raises:
            SEProjectToolUnauthorizedError: If the store has no token or its keyring fails.
        """
        if self.token is not None:
            return self.token
        self.logger.debug("Reading the %s token for %s.", self.ADAPTER_ID, operation)
        try:
            self.token = self.store.read_token(CredentialName.LINEAR).secret()
        except (SECredentialMissingError, SECredentialKeyringError) as error:
            raise self._unsupported(
                SEProjectToolUnauthorizedError,
                operation,
                "No linear token in HSCAFFOLD_LINEAR_TOKEN nor in the keyring.",
                self.UNAUTHORIZED_ACTION,
            ) from error
        return self.token

    def _headers(self, token: str) -> Dict[str, str]:
        """Build the headers of a request.

        Args:
            token (str): The token.

        Returns:
            Dict[str, str]: The content type and the authorisation.
        """
        self.logger.debug("Building the request headers.")
        authorization = token if token.startswith(self.API_KEY_PREFIX) else f"Bearer {token}"
        return {"Content-Type": "application/json", "Authorization": authorization}

    def _decode(self, raw: bytes) -> Dict[str, JsonValue]:
        """Decode a body as a JSON object.

        Args:
            raw (bytes): The body.

        Returns:
            Dict[str, JsonValue]: The object, empty when the body is empty, not JSON or not an object.
        """
        try:
            decoded: JsonValue = json.loads(raw.decode("utf-8"))
        except ValueError:
            self.logger.debug("The body is not JSON.")
            return {}
        return decoded if isinstance(decoded, dict) else {}

    def _first_error(self, body: Dict[str, JsonValue]) -> Tuple[str, str]:
        """Read the message and the code of the first GraphQL error.

        Args:
            body (Dict[str, JsonValue]): The decoded answer.

        Returns:
            Tuple[str, str]: The message and the code, each empty when absent.
        """
        self.logger.debug("Reading the first GraphQL error.")
        errors = body.get("errors")
        if not isinstance(errors, list) or not errors or not isinstance(errors[0], dict):
            return "", ""
        first = errors[0]
        message = first.get("message")
        extensions = first.get("extensions")
        code = extensions.get("code") if isinstance(extensions, dict) else None
        return (message if isinstance(message, str) else ""), (code if isinstance(code, str) else "")

    def _once(
        self, operation: str, operation_name: str, payload: bytes, token: str
    ) -> Tuple[int, Dict[str, JsonValue]]:
        """Send one request and decode its answer.

        Args:
            operation (str): The operation that calls.
            operation_name (str): The GraphQL operation name, for the log.
            payload (bytes): The JSON body.
            token (str): The token.

        Returns:
            Tuple[int, Dict[str, JsonValue]]: The HTTP status and the decoded body.

        Raises:
            SEProjectToolUnreachableError: If Linear cannot be reached.
        """
        self.logger.debug("Sending the Linear operation %s for %s.", operation_name, operation)
        request = Request(self.endpoint, data=payload, headers=self._headers(token), method="POST")  # noqa: S310
        try:
            with urlopen(request, timeout=self.timeout_s) as response:  # noqa: S310
                return int(response.status), self._decode(response.read())
        except HTTPError as error:
            return int(error.code), self._decode(error.read())
        except (URLError, TimeoutError, ConnectionError, HTTPException) as error:
            raise self._unsupported(
                SEProjectToolUnreachableError,
                operation,
                f"Cannot reach Linear for {operation}: {type(error).__name__}.",
                "Check the network, then try again.",
            ) from error

    def _outcome(
        self, operation: str, status: int, body: Dict[str, JsonValue], token: str
    ) -> Optional[Dict[str, JsonValue]]:
        """Judge one answer.

        Args:
            operation (str): The operation that calls.
            status (int): The HTTP status.
            body (Dict[str, JsonValue]): The decoded body.
            token (str): The token, masked in any quoted message.

        Returns:
            Optional[Dict[str, JsonValue]]: The data object, or ``None`` when the call must be sent again.

        Raises:
            SEProjectToolUnauthorizedError: On a refused credential.
            SEProjectToolRefusedError: On any other error.
        """
        message, code = self._first_error(body)
        self.logger.debug("Linear answered %s with status %d.", operation, status)
        if status == 429 or code == self.RATE_CODE:
            return None
        if status in (401, 403) or code in self.AUTH_CODES:
            raise self._unsupported(
                SEProjectToolUnauthorizedError,
                operation,
                f"Linear refused the linear token with status {status}.",
                self.UNAUTHORIZED_ACTION,
            )
        if status >= 400 or "errors" in body:
            reason = (message or f"status {status}").replace(token, "***").rstrip(".")
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                f"Linear refused {operation}: {reason}.",
                "Check the call, the token permissions and the workspace.",
            )
        data = body.get("data")
        return data if isinstance(data, dict) else {}

    ############################
    # Publicly Exposed Methods #
    ############################

    def execute(
        self, operation: str, operation_name: str, query: str, variables: Dict[str, JsonValue]
    ) -> Dict[str, JsonValue]:
        """Send one GraphQL document, retrying after a rate limit at most ``RETRY_COUNT`` times.

        Args:
            operation (str): The operation of the adapter interface that calls, as errors name it.
            operation_name (str): The GraphQL operation name sent.
            query (str): The GraphQL document.
            variables (Dict[str, JsonValue]): The variables of the document.

        Returns:
            Dict[str, JsonValue]: The ``data`` object of the answer.

        Raises:
            SEProjectToolUnauthorizedError: If the token is missing or refused.
            SEProjectToolRateLimitedError: If the rate limit lasts through every retry.
            SEProjectToolUnreachableError: If Linear cannot be reached.
            SEProjectToolRefusedError: If Linear answers with any other error.
        """
        token = self._token(operation)
        payload = json.dumps({"operationName": operation_name, "query": query, "variables": variables}).encode("utf-8")
        retries = 0
        while True:
            status, body = self._once(operation, operation_name, payload, token)
            data = self._outcome(operation, status, body, token)
            if data is not None:
                self.logger.debug("Linear answered %s for %s.", operation_name, operation)
                return data
            if retries >= self.RETRY_COUNT:
                raise self._unsupported(
                    SEProjectToolRateLimitedError,
                    operation,
                    f"Linear still rate-limits the calls after {retries} retries.",
                    "Wait for the limit to reset, then try again.",
                )
            retries += 1
            self.logger.warning("Rate limited by Linear, retry %d of %d.", retries, self.RETRY_COUNT)
            time.sleep(self.retry_wait_s)

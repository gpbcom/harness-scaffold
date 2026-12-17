from __future__ import annotations

# Standard library imports
import http.client
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Set, Tuple, Type

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.exception import SECredentialKeyringError, SECredentialMissingError
from hscaffold.core.credential.store import CredentialStore
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.core.credential.token.token import CredentialToken
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)


class TrelloApi:
    """Sends one call to Trello's REST API with the credentials of the store.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter, carried by every error.
        BASE_URL (ClassVar[str]): The address of Trello's REST API.
        KEY_CREDENTIAL (ClassVar[CredentialName]): The credential that holds the API key.
        TOKEN_CREDENTIAL (ClassVar[CredentialName]): The credential that holds the API token.
        ATTEMPTS_MAX (ClassVar[int]): The calls made in all when Trello rate-limits.
        RETRY_WAIT_S (ClassVar[float]): The default wait, in seconds, times the attempt number.
        TIMEOUT_S (ClassVar[float]): The timeout of one call, in seconds.
        REASON_CHARS_MAX (ClassVar[int]): The characters of Trello's answer that an error quotes.
        PERMISSIONS (ClassVar[Tuple[str, ...]]): The permissions a token may grant.
        MASK (ClassVar[str]): The text that replaces a secret in a quoted reason.
        store (CredentialStore): The store that holds the key and the token.
        base_url (str): The address of the API, with no trailing slash.
        retry_wait_s (float): The wait, in seconds, times the attempt number, after a rate limit.
        key_secret (Optional[str]): The API key, cached at the first call.
        token_secret (Optional[str]): The API token, cached at the first call.
        logger (Logger): Logger of the class.

    Notes:
        - **The key and the token are sent in the ``Authorization`` header, never in a query string or a body, and
          never logged or quoted.**
        - ``permissions`` also puts the token in the path of ``GET /tokens/<token>``, as Trello's API asks: that
          address is never logged and never quoted in an error.
        - The parameters of a POST or a PUT go in a UTF-8 form body, so that a long card description is no part of
          the address. Those of a GET or a DELETE go in the query string.
        - A credential with a line break, a control character or a non-ASCII character is refused before any
          address or header is built.
    """

    ADAPTER_ID: ClassVar[str] = "trello"
    BASE_URL: ClassVar[str] = "https://api.trello.com/1"
    KEY_CREDENTIAL: ClassVar[CredentialName] = CredentialName.TRELLO_KEY
    TOKEN_CREDENTIAL: ClassVar[CredentialName] = CredentialName.TRELLO
    ATTEMPTS_MAX: ClassVar[int] = 3
    RETRY_WAIT_S: ClassVar[float] = 2.0
    TIMEOUT_S: ClassVar[float] = 30.0
    REASON_CHARS_MAX: ClassVar[int] = 200
    PERMISSIONS: ClassVar[Tuple[str, ...]] = ("read", "write")
    MASK: ClassVar[str] = "********"

    def __init__(
        self,
        store: Optional[CredentialStore] = None,
        base_url: Optional[str] = None,
        retry_wait_s: Optional[float] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the client, with no I/O and no credential read.

        Args:
            store (Optional[CredentialStore]): The credential store, a default one when ``None``.
            base_url (Optional[str]): The address of the API, ``BASE_URL`` when ``None``.
            retry_wait_s (Optional[float]): The wait after a rate limit, ``RETRY_WAIT_S`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.store = store if store is not None else CredentialStore()
        self.base_url = (base_url if base_url is not None else self.BASE_URL).rstrip("/")
        self.retry_wait_s = retry_wait_s if retry_wait_s is not None else self.RETRY_WAIT_S
        self.key_secret: Optional[str] = None
        self.token_secret: Optional[str] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _fail(
        self,
        error_class: Type[SEProjectToolError],
        operation: str,
        cause: str,
        action: str,
        origin: Optional[BaseException] = None,
    ) -> SEProjectToolError:
        """Build one failure's error.

        Args:
            error_class (Type[SEProjectToolError]): The class of the error.
            operation (str): The operation that failed.
            cause (str): The cause sentence.
            action (str): The action sentence.
            origin (Optional[BaseException]): The error that caused it, only its type is logged.

        Returns:
            SEProjectToolError: The error to raise.
        """
        self.logger.debug(
            "Built %s for %s%s.",
            error_class.__name__,
            operation,
            " from " + type(origin).__name__ if origin is not None else "",
        )
        return error_class(self.ADAPTER_ID, operation, cause, action)

    def _read(self, name: CredentialName, operation: str) -> str:
        """Read one credential of the store.

        Args:
            name (CredentialName): The credential to read.
            operation (str): The operation that needs it.

        Returns:
            str: The secret, in clear.

        Raises:
            SEProjectToolUnauthorizedError: If the store holds no such credential.
        """
        try:
            secret = self.store.read_token(name).secret()
        except (SECredentialMissingError, SECredentialKeyringError) as error:
            variable = CredentialToken.variable_of(name)
            self.logger.error("No %s credential for %s: %s.", name.value, operation, type(error).__name__)
            raise self._fail(
                SEProjectToolUnauthorizedError,
                operation,
                f"No {name.value} credential is available for Trello.",
                f"Run hscaffold credentials set {name.value}, or set {variable}.",
                error,
            ) from error
        self.logger.debug("Read the %s credential for %s.", name.value, operation)
        return secret

    def _checked(self, name: CredentialName, secret: str, operation: str) -> str:
        """Refuse a secret that cannot travel in a header or an address.

        Args:
            name (CredentialName): The credential the secret belongs to.
            secret (str): The secret, in clear.
            operation (str): The operation that needs it.

        Returns:
            str: The same secret.

        Raises:
            SEProjectToolUnauthorizedError: If the secret holds a character that is not printable ASCII.
        """
        if secret.isascii() and secret.isprintable():
            return secret
        self.logger.error("The %s credential for %s holds an unusable character.", name.value, operation)
        raise self._fail(
            SEProjectToolUnauthorizedError,
            operation,
            f"The {name.value} credential holds a line break, a control character or a non-ASCII character.",
            f"Run hscaffold credentials set {name.value} with a value that holds none.",
        )

    def _credentials(self, operation: str) -> Tuple[str, str]:
        """Return the key and the token, read from the store at the first call only.

        Args:
            operation (str): The operation that needs them.

        Returns:
            Tuple[str, str]: The key, then the token.
        """
        self.logger.debug("Reading the credentials for %s if not cached.", operation)
        if self.key_secret is None:
            self.key_secret = self._checked(self.KEY_CREDENTIAL, self._read(self.KEY_CREDENTIAL, operation), operation)
        if self.token_secret is None:
            self.token_secret = self._checked(
                self.TOKEN_CREDENTIAL, self._read(self.TOKEN_CREDENTIAL, operation), operation
            )
        return self.key_secret, self.token_secret

    def _reason(self, body: str, key: str, token: str) -> str:
        """Cut Trello's answer and hide the credentials in it.

        Args:
            body (str): The text of the answer.
            key (str): The API key.
            token (str): The API token.

        Returns:
            str: The reason, with the secrets replaced and at most ``REASON_CHARS_MAX`` characters.
        """
        text = body.strip()
        for secret in (key, token):
            if secret:
                text = text.replace(secret, self.MASK)
        text = text[: self.REASON_CHARS_MAX]
        self.logger.debug("Cut the answer to %d characters.", len(text))
        return text if text else "no reason given"

    def _wait(self, retry_after: Optional[str], attempt: int, operation: str) -> None:
        """Wait before the next attempt after a rate limit.

        Args:
            retry_after (Optional[str]): The ``Retry-After`` header, in seconds, when the answer has one.
            attempt (int): The number of the attempt that was limited, from 1.
            operation (str): The operation being retried.
        """
        wait_s = self.retry_wait_s * attempt
        if retry_after is not None:
            try:
                wait_s = max(0.0, float(retry_after))
            except ValueError:
                self.logger.warning("Ignored an unreadable Retry-After header for %s.", operation)
        self.logger.info("Trello rate-limited %s: waiting %.1f s before attempt %d.", operation, wait_s, attempt + 1)
        time.sleep(wait_s)

    def _unreachable(self, operation: str, method: str, error: BaseException) -> SEProjectToolError:
        """Build the error of a call that got no complete answer.

        Args:
            operation (str): The operation, for the errors.
            method (str): The HTTP method.
            error (BaseException): The failure, only its type is logged and it is never chained.

        Returns:
            SEProjectToolError: The error to raise.
        """
        return self._fail(
            SEProjectToolUnreachableError,
            operation,
            f"Trello could not be reached for {operation}.",
            "Check the network and retry.",
            error,
        )

    def _error_body(self, answer: urllib.error.HTTPError, operation: str, method: str) -> str:
        """Read the body of an error answer, and close it.

        Args:
            answer (urllib.error.HTTPError): The answer.
            operation (str): The operation, for the errors.
            method (str): The HTTP method.

        Returns:
            str: The body text.

        Raises:
            SEProjectToolUnreachableError: If the answer is cut.
        """
        try:
            return answer.read().decode("utf-8", errors="replace")
        except (http.client.HTTPException, OSError) as error:
            self.logger.error("Trello %s %s was cut: %s.", operation, method, type(error).__name__)
            raise self._unreachable(operation, method, error) from None
        finally:
            answer.close()

    def _send(
        self, method: str, url: str, headers: Dict[str, str], operation: str, data: Optional[bytes] = None
    ) -> Tuple[int, str, Optional[str]]:
        """Send one HTTP call.

        Args:
            method (str): The HTTP method.
            url (str): The full address.
            headers (Dict[str, str]): The headers.
            operation (str): The operation, for the errors.
            data (Optional[bytes]): The body, ``None`` for a call with none.

        Returns:
            Tuple[int, str, Optional[str]]: The status, the body text and the ``Retry-After`` header.

        Raises:
            SEProjectToolUnreachableError: If there is no complete answer.
        """
        self.logger.debug("Sending %s for %s.", method, operation)
        call = urllib.request.Request(url, data=data, method=method, headers=headers)  # noqa: S310
        try:
            with urllib.request.urlopen(call, timeout=self.TIMEOUT_S) as answer:  # noqa: S310
                body = answer.read().decode("utf-8", errors="replace")
                status = int(answer.status)
                return status, body, None
        except urllib.error.HTTPError as error:
            retry_after = error.headers.get("Retry-After") if error.headers is not None else None
            return int(error.code), self._error_body(error, operation, method), retry_after
        except (urllib.error.URLError, http.client.HTTPException, OSError) as error:
            self.logger.error("Trello %s %s was not reached: %s.", operation, method, type(error).__name__)
            raise self._unreachable(operation, method, error) from None

    def _parse(self, body: str, status: int, operation: str) -> JsonValue:
        """Parse the body of a 2xx answer.

        Args:
            body (str): The body text.
            status (int): The HTTP status.
            operation (str): The operation, for the errors.

        Returns:
            JsonValue: The parsed JSON, ``None`` for an empty body.

        Raises:
            SEProjectToolRefusedError: If the body is not JSON, such as a page of a proxy.
        """
        self.logger.debug("Parsing %d characters of answer.", len(body))
        if not body.strip():
            return None
        try:
            parsed: JsonValue = json.loads(body)
        except ValueError as error:
            self.logger.error("Trello %s answered %d with a body that is not JSON.", operation, status)
            raise self._fail(
                SEProjectToolRefusedError,
                operation,
                f"Trello answered {status} to {operation} with a body that is not JSON.",
                "Check the network and any proxy, then retry.",
                error,
            ) from None
        return parsed

    def _refuse(
        self,
        status: int,
        body: str,
        operation: str,
        refusal: Type[SEProjectToolError],
        key: str,
        token: str,
    ) -> SEProjectToolError:
        """Map one answer that is neither 2xx nor a rate limit to its error.

        Args:
            status (int): The HTTP status.
            body (str): The text of the answer.
            operation (str): The operation that failed.
            refusal (Type[SEProjectToolError]): The class for any other refusal.
            key (str): The API key.
            token (str): The API token.

        Returns:
            SEProjectToolError: The error to raise.
        """
        self.logger.debug("Mapping status %d of %s.", status, operation)
        if status == 401:
            return self._fail(
                SEProjectToolUnauthorizedError,
                operation,
                f"Trello refused the credentials for {operation}.",
                f"Run hscaffold credentials set {self.KEY_CREDENTIAL.value} and hscaffold credentials set "
                f"{self.TOKEN_CREDENTIAL.value}.",
            )
        reason = self._reason(body, key, token)
        error_class = SEProjectToolRefusedError if status == 404 else refusal
        return self._fail(
            error_class,
            operation,
            f"Trello answered {status} to {operation}: {reason}.",
            "Check the board, the card and the token, then retry.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def request(
        self,
        method: str,
        path: str,
        operation: str,
        params: Optional[Dict[str, str]] = None,
        refusal: Type[SEProjectToolError] = SEProjectToolRefusedError,
    ) -> JsonValue:
        """Send one authenticated call and return its parsed JSON answer.

        Args:
            method (str): GET, POST, PUT or DELETE.
            path (str): The path, starting with ``/``.
            operation (str): The operation, for the errors and the logs.
            params (Optional[Dict[str, str]]): The query string of a GET or a DELETE, the form body of a POST or
                a PUT.
            refusal (Type[SEProjectToolError]): The error for a refusal other than 401, 404 and 429.

        Returns:
            JsonValue: The JSON body of a 2xx answer, ``None`` for an empty body.

        Raises:
            SEProjectToolUnauthorizedError: If a credential is missing or refused.
            SEProjectToolRateLimitedError: If Trello rate-limits every attempt.
            SEProjectToolUnreachableError: If Trello cannot be reached.
            SEProjectToolError: The ``refusal`` class, for any other refusal.
        """
        key, token = self._credentials(operation)
        url = self.base_url + path
        encoded = urllib.parse.urlencode(params) if params else ""
        data: Optional[bytes] = None
        headers = {
            "Authorization": f'OAuth oauth_consumer_key="{key}", oauth_token="{token}"',
            "Accept": "application/json",
        }
        if method in ("POST", "PUT"):
            data = encoded.encode("utf-8")
            headers["Content-Type"] = "application/x-www-form-urlencoded; charset=utf-8"
        elif encoded:
            url += "?" + encoded
        for attempt in range(1, self.ATTEMPTS_MAX + 1):
            status, body, retry_after = self._send(method, url, headers, operation, data)
            self.logger.debug("Trello %s %s answered %d.", operation, method, status)
            if 200 <= status < 300:
                self.logger.info("Trello %s done: %s %d.", operation, method, status)
                return self._parse(body, status, operation)
            if status != 429:
                self.logger.error("Trello %s %s was refused with status %d.", operation, method, status)
                raise self._refuse(status, body, operation, refusal, key, token)
            if attempt < self.ATTEMPTS_MAX:
                self._wait(retry_after, attempt, operation)
        self.logger.error("Trello %s %s was rate-limited %d times.", operation, method, self.ATTEMPTS_MAX)
        raise self._fail(
            SEProjectToolRateLimitedError,
            operation,
            f"Trello rate-limited {operation} {self.ATTEMPTS_MAX} times.",
            "Wait a few seconds and retry.",
        )

    def permissions(self, operation: str) -> List[str]:
        """List the permissions the token grants.

        Args:
            operation (str): The operation, for the errors and the logs.

        Returns:
            List[str]: The sorted subset of ``PERMISSIONS`` that at least one permission grants.
        """
        _key, token = self._credentials(operation)
        quoted = urllib.parse.quote(token, safe="")
        answer = self.request("GET", f"/tokens/{quoted}", operation, params={"fields": "permissions"})
        granted: Set[str] = set()
        entries = answer.get("permissions") if isinstance(answer, dict) else None
        if isinstance(entries, list):
            for entry in entries:
                if isinstance(entry, dict):
                    granted.update(name for name in self.PERMISSIONS if entry.get(name) is True)
        self.logger.debug("The token grants %d permissions.", len(granted))
        return sorted(granted)

from __future__ import annotations

# Standard library imports
import json
import time
from email.message import Message
from http.client import HTTPException
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, NoReturn, Optional, Tuple, Union
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import Request, urlopen

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.exception import SECredentialKeyringError, SECredentialMissingError
from hscaffold.core.credential.store import CredentialStore
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostError,
    SEGitHostNotFoundError,
    SEGitHostRateLimitedError,
    SEGitHostRefusedError,
    SEGitHostUnauthorizedError,
    SEGitHostUnreachableError,
)


class GitLabApi:
    """Make calls to the GitLab REST API v4 with the standard library, using the token of the credential store.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter, as the errors name it.
        CREDENTIAL (ClassVar[CredentialName]): The credential the token is read from.
        DEFAULT_SITE (ClassVar[str]): The site used when ``git.site`` is not set.
        API_PATH (ClassVar[str]): The path of the API below the site.
        TOKEN_HEADER (ClassVar[str]): The request header that carries the token.
        TIMEOUT_S (ClassVar[float]): The timeout of one call, in seconds.
        RETRY_MAX (ClassVar[int]): The most retries of one call after a rate limit.
        RETRY_WAIT_S_MAX (ClassVar[float]): The longest wait before a retry, in seconds.
        PAGE_SIZE_ITEMS (ClassVar[int]): The number of items asked for in each page.
        UNAUTHORIZED_ACTION (ClassVar[str]): The action that sets the token.
        site (str): The site, with no trailing ``/``.
        repository (Optional[str]): The repository, ``group/project``.
        store (Optional[CredentialStore]): The store the token is read from, made at the first call when ``None``.
        token (Optional[str]): The token, read at the first call.
        logger (Logger): Logger of the class.

    Notes:
        - **The token is sent only in the ``PRIVATE-TOKEN`` header, and is never logged, quoted in an error or put
          in an address.**
        - Only ``http`` and ``https`` addresses are opened.
    """

    ADAPTER_ID: ClassVar[str] = "gitlab"
    CREDENTIAL: ClassVar[CredentialName] = CredentialName.GITLAB
    DEFAULT_SITE: ClassVar[str] = "https://gitlab.com"
    API_PATH: ClassVar[str] = "/api/v4"
    TOKEN_HEADER: ClassVar[str] = "PRIVATE-TOKEN"
    TIMEOUT_S: ClassVar[float] = 30.0
    RETRY_MAX: ClassVar[int] = 3
    RETRY_WAIT_S_MAX: ClassVar[float] = 60.0
    PAGE_SIZE_ITEMS: ClassVar[int] = 100
    UNAUTHORIZED_ACTION: ClassVar[str] = "Run hscaffold credentials set gitlab, or set HSCAFFOLD_GITLAB_TOKEN."

    def __init__(
        self,
        site: Optional[str],
        repository: Optional[str],
        store: Optional[CredentialStore] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create one client.

        Args:
            site (Optional[str]): The site, ``DEFAULT_SITE`` when ``None``.
            repository (Optional[str]): The repository, ``group/project``.
            store (Optional[CredentialStore]): The credential store, a default one at the first call when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.site = (site if site else self.DEFAULT_SITE).rstrip("/")
        self.repository = repository
        self.store = store
        self.token: Optional[str] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unsupported(self, error_type: type, operation: str, cause: str, action: str) -> SEGitHostError:
        """Log and build one Git host error.

        Args:
            error_type (type): The ``SEGitHost*Error`` class.
            operation (str): The operation that failed.
            cause (str): One sentence that names what went wrong.
            action (str): One sentence that says what to do next.

        Returns:
            SEGitHostError: The error to raise.
        """
        self.logger.error("GitLab operation %s failed: %s.", operation, error_type.__name__)
        built: SEGitHostError = error_type(self.ADAPTER_ID, operation, cause, action)
        return built

    def _token(self, operation: str) -> str:
        """Read the token from the store, once.

        Args:
            operation (str): The operation that needs it.

        Returns:
            str: The token.

        Raises:
            SEGitHostUnauthorizedError: If the store has no token or its keyring fails.
        """
        if self.token is not None:
            return self.token
        self.logger.debug("Reading the %s token for %s.", self.ADAPTER_ID, operation)
        if self.store is None:
            self.store = CredentialStore()
        try:
            self.token = self.store.read_token(self.CREDENTIAL).secret()
        except (SECredentialMissingError, SECredentialKeyringError) as error:
            raise self._unsupported(
                SEGitHostUnauthorizedError,
                operation,
                "No gitlab token in HSCAFFOLD_GITLAB_TOKEN nor in the keyring.",
                self.UNAUTHORIZED_ACTION,
            ) from error
        return self.token

    def _body(self, raw: bytes) -> JsonValue:
        """Decode a body as JSON.

        Args:
            raw (bytes): The body.

        Returns:
            JsonValue: The parsed JSON, or ``None`` when the body is empty or not JSON.
        """
        if not raw.strip():
            return None
        try:
            decoded: JsonValue = json.loads(raw.decode("utf-8"))
        except ValueError:
            self.logger.debug("The body is not JSON.")
            return None
        return decoded

    def _reason(self, body: JsonValue, status: int) -> str:
        """Read the reason of the host from an error body.

        Args:
            body (JsonValue): The decoded error body.
            status (int): The HTTP status.

        Returns:
            str: The ``message`` of the body, else its ``error``, else the status.
        """
        self.logger.debug("Reading the reason of status %d.", status)
        if isinstance(body, dict):
            for key in ("message", "error"):
                found = body.get(key)
                if isinstance(found, str) and found.strip():
                    return found.strip().rstrip(".")
                if isinstance(found, (list, dict)) and found:
                    return json.dumps(found)
        return str(status)

    def _wait_s(self, headers: Message[str, str]) -> float:
        """Say how long to wait after a rate limit.

        Args:
            headers (Message[str, str]): The response headers.

        Returns:
            float: The ``Retry-After`` seconds, 1 when absent, at most ``RETRY_WAIT_S_MAX``.
        """
        wait_s = 1.0
        retry_after = headers.get("Retry-After")
        if retry_after is not None:
            try:
                wait_s = float(retry_after.strip())
            except ValueError:
                self.logger.debug("The Retry-After header is not a number.")
        bounded = max(0.0, min(wait_s, self.RETRY_WAIT_S_MAX))
        self.logger.debug("A rate limit asks for %s s, waiting %s s.", wait_s, bounded)
        return bounded

    def _failure(self, operation: str, path: str, error: HTTPError) -> NoReturn:
        """Raise the error of an HTTP status that ends the call.

        Args:
            operation (str): The operation that failed.
            path (str): The path called, with no query.
            error (HTTPError): The HTTP error.

        Raises:
            SEGitHostUnauthorizedError: On a 401 or a 403 for an insufficient scope.
            SEGitHostNotFoundError: On a 404.
            SEGitHostUnreachableError: On a 5xx.
            SEGitHostRefusedError: On any other status.
        """
        status = error.code
        body = self._body(error.read())
        self.logger.debug("GitLab answered %s with status %d.", path, status)
        if status == 401:
            raise self._unsupported(
                SEGitHostUnauthorizedError,
                operation,
                "GitLab refused the gitlab token with status 401.",
                self.UNAUTHORIZED_ACTION,
            ) from error
        if status == 403 and isinstance(body, dict) and body.get("error") == "insufficient_scope":
            scope = body.get("scope")
            named = scope if isinstance(scope, str) and scope.strip() else "api"
            raise self._unsupported(
                SEGitHostUnauthorizedError,
                operation,
                f"The gitlab token lacks the {named} scope for {operation}.",
                f"Give the gitlab token the {named} scope, then run hscaffold credentials set gitlab.",
            ) from error
        if status == 404:
            raise self._unsupported(
                SEGitHostNotFoundError,
                operation,
                f"GitLab has nothing at {path}.",
                "Check git.repository, git.site and the token scopes.",
            ) from error
        if status >= 500:
            raise self._unsupported(
                SEGitHostUnreachableError,
                operation,
                f"GitLab at {self.site} answered {operation} with status {status}.",
                "Try again later.",
            ) from error
        raise self._unsupported(
            SEGitHostRefusedError,
            operation,
            f"GitLab refused the call with status {status}: {self._reason(body, status)}.",
            "Check the call, the token scopes and the repository settings.",
        ) from error

    def _once(
        self, operation: str, method: str, url: str, body: Optional[Dict[str, JsonValue]], token: str
    ) -> Union[HTTPError, Tuple[JsonValue, Message[str, str]]]:
        """Send one request and decode its answer.

        Args:
            operation (str): The operation that calls.
            method (str): The HTTP method.
            url (str): The address.
            body (Optional[Dict[str, JsonValue]]): The JSON body, if any.
            token (str): The token.

        Returns:
            Union[HTTPError, Tuple[JsonValue, Message[str, str]]]: The HTTP error the host answered, or the decoded
            body (``None`` when empty) and the headers.

        Raises:
            SEGitHostUnreachableError: If the host cannot be reached.
            SEGitHostRefusedError: If the answer is not JSON.
        """
        self.logger.debug("Sending %s %s.", method, urlsplit(url).path)
        headers = {"Accept": "application/json", self.TOKEN_HEADER: token, "User-Agent": "hscaffold"}
        data: Optional[bytes] = None
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        request = Request(url, data=data, headers=headers, method=method)  # noqa: S310
        try:
            with urlopen(request, timeout=self.TIMEOUT_S) as response:  # noqa: S310
                raw = response.read()
                answered = response.headers
        except HTTPError as error:
            return error
        except (URLError, TimeoutError, ConnectionError, HTTPException) as error:
            raise self._unsupported(
                SEGitHostUnreachableError,
                operation,
                f"Cannot reach GitLab at {self.site} for {operation}: {type(error).__name__}.",
                "Check the network and git.site, then try again.",
            ) from error
        if not raw.strip():
            return None, answered
        try:
            decoded: JsonValue = json.loads(raw.decode("utf-8"))
        except ValueError as error:
            raise self._unsupported(
                SEGitHostRefusedError,
                operation,
                "The GitLab answer is not JSON.",
                "Check git.site, then try again.",
            ) from error
        return decoded, answered

    def _send(
        self,
        operation: str,
        method: str,
        path: str,
        query: Optional[Dict[str, str]] = None,
        body: Optional[Dict[str, JsonValue]] = None,
    ) -> Tuple[JsonValue, Message[str, str]]:
        """Send one request, retrying after a rate limit at most ``RETRY_MAX`` times.

        Args:
            operation (str): The operation that calls.
            method (str): The HTTP method.
            path (str): The path below ``base_url()``, starting with ``/``.
            query (Optional[Dict[str, str]]): The query parameters, if any.
            body (Optional[Dict[str, JsonValue]]): The JSON body, if any.

        Returns:
            Tuple[JsonValue, Message[str, str]]: The decoded body and the response headers.

        Raises:
            SEGitHostUnreachableError: If the address is not an HTTP one.
            SEGitHostRateLimitedError: If the rate limit lasts through every retry.
            SEGitHostError: For any other failure of the call.
        """
        url = self.base_url() + path
        if urlsplit(url).scheme not in ("http", "https"):
            raise self._unsupported(
                SEGitHostUnreachableError,
                operation,
                "The GitLab address is not an http or https one.",
                "Set git.site to an http or https address.",
            )
        if query:
            url = f"{url}?{urlencode(query)}"
        token = self._token(operation)
        retries = 0
        while True:
            outcome = self._once(operation, method, url, body, token)
            if not isinstance(outcome, HTTPError):
                return outcome
            error = outcome
            if error.code != 429:
                self._failure(operation, path, error)
            if retries >= self.RETRY_MAX:
                raise self._unsupported(
                    SEGitHostRateLimitedError,
                    operation,
                    f"GitLab still rate-limits the calls after {retries} retries.",
                    "Wait for the limit to reset, then try again.",
                ) from error
            retries += 1
            wait_s = self._wait_s(error.headers)
            self.logger.info("Rate limited by GitLab, retry %d of %d in %s s.", retries, self.RETRY_MAX, wait_s)
            error.close()
            time.sleep(wait_s)

    ############################
    # Publicly Exposed Methods #
    ############################

    def base_url(self) -> str:
        """Build the address of the API.

        Returns:
            str: The site and the API path.
        """
        return self.site + self.API_PATH

    def project_path(self, operation: str, path: str = "") -> str:
        """Build the path of the project, and of a resource below it.

        Args:
            operation (str): The operation that asks.
            path (str): The path below the project, empty for the project itself.

        Returns:
            str: ``/projects/<encoded repository>`` followed by the path.

        Raises:
            SEGitHostRefusedError: If no repository is set.
        """
        if self.repository is None:
            raise self._unsupported(
                SEGitHostRefusedError,
                operation,
                "No git.repository is set.",
                "Set git.repository in harness.yaml, such as group/project.",
            )
        self.logger.debug("Building the project path for %s.", operation)
        return "/projects/" + quote(self.repository, safe="") + path

    def get(self, operation: str, path: str, query: Optional[Dict[str, str]] = None) -> JsonValue:
        """Read one resource.

        Args:
            operation (str): The operation that calls.
            path (str): The path below ``base_url()``, starting with ``/``.
            query (Optional[Dict[str, str]]): The query parameters, if any.

        Returns:
            JsonValue: The parsed answer, ``None`` when it is empty.
        """
        self.logger.debug("Getting %s for %s.", path, operation)
        decoded, _ = self._send(operation, "GET", path, query)
        return decoded

    def post(self, operation: str, path: str, body: Dict[str, JsonValue]) -> JsonValue:
        """Create one resource.

        Args:
            operation (str): The operation that calls.
            path (str): The path below ``base_url()``, starting with ``/``.
            body (Dict[str, JsonValue]): The JSON body.

        Returns:
            JsonValue: The parsed answer, ``None`` when it is empty.
        """
        self.logger.debug("Posting %s for %s.", path, operation)
        decoded, _ = self._send(operation, "POST", path, None, body)
        return decoded

    def put(self, operation: str, path: str, body: Dict[str, JsonValue]) -> JsonValue:
        """Update one resource.

        Args:
            operation (str): The operation that calls.
            path (str): The path below ``base_url()``, starting with ``/``.
            body (Dict[str, JsonValue]): The JSON body.

        Returns:
            JsonValue: The parsed answer, ``None`` when it is empty.
        """
        self.logger.debug("Putting %s for %s.", path, operation)
        decoded, _ = self._send(operation, "PUT", path, None, body)
        return decoded

    def patch(self, operation: str, path: str, body: Dict[str, JsonValue]) -> JsonValue:
        """Change part of one resource.

        Args:
            operation (str): The operation that calls.
            path (str): The path below ``base_url()``, starting with ``/``.
            body (Dict[str, JsonValue]): The JSON body.

        Returns:
            JsonValue: The parsed answer, ``None`` when it is empty.
        """
        self.logger.debug("Patching %s for %s.", path, operation)
        decoded, _ = self._send(operation, "PATCH", path, None, body)
        return decoded

    def delete(self, operation: str, path: str) -> None:
        """Delete one resource.

        Args:
            operation (str): The operation that calls.
            path (str): The path below ``base_url()``, starting with ``/``.
        """
        self.logger.debug("Deleting %s for %s.", path, operation)
        self._send(operation, "DELETE", path)

    def get_all(self, operation: str, path: str, query: Optional[Dict[str, str]] = None) -> List[JsonValue]:
        """Read a list, page after page, until ``X-Next-Page`` is absent or empty.

        Args:
            operation (str): The operation that calls.
            path (str): The path below ``base_url()``, starting with ``/``.
            query (Optional[Dict[str, str]]): The query parameters of every page, if any.

        Returns:
            List[JsonValue]: The items of every page, in order.
        """
        items: List[JsonValue] = []
        page = "1"
        while page:
            asked = {**(query or {}), "per_page": str(self.PAGE_SIZE_ITEMS), "page": page}
            decoded, headers = self._send(operation, "GET", path, asked)
            if isinstance(decoded, list):
                items.extend(decoded)
            page = (headers.get("X-Next-Page") or "").strip()
        self.logger.debug("Read %d items for %s.", len(items), operation)
        return items

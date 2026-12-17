from __future__ import annotations

# Standard library imports
import json
import re
import time
from email.message import Message
from http.client import HTTPException
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, NoReturn, Optional, Tuple, Union
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.exception import SECredentialKeyringError, SECredentialMissingError
from hscaffold.core.credential.store import CredentialStore
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostError,
    SEGitHostNotFoundError,
    SEGitHostRateLimitedError,
    SEGitHostRefusedError,
    SEGitHostUnauthorizedError,
    SEGitHostUnreachableError,
)


class GitHubClient:
    """Make REST and GraphQL calls to GitHub with the standard library, using the store's token.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter, as the errors name it.
        CREDENTIAL (ClassVar[CredentialName]): The credential that holds the token.
        PUBLIC_SITE (ClassVar[str]): The address of public GitHub.
        PUBLIC_API (ClassVar[str]): The REST address of public GitHub.
        PUBLIC_GRAPHQL (ClassVar[str]): The GraphQL address of public GitHub.
        ENTERPRISE_API_PATH (ClassVar[str]): The REST path below an enterprise site.
        ENTERPRISE_GRAPHQL_PATH (ClassVar[str]): The GraphQL path below an enterprise site.
        API_VERSION (ClassVar[str]): The REST API version sent in each call.
        TIMEOUT_S (ClassVar[int]): The timeout of one call, in seconds.
        RETRY_LIMIT (ClassVar[int]): The most retries after a rate limit.
        RETRY_WAIT_S_MAX (ClassVar[int]): The longest wait before a retry, in seconds.
        DEFAULT_RETRY_WAIT_S (ClassVar[int]): The wait when the host says nothing, in seconds.
        PAGE_SIZE_ITEMS (ClassVar[int]): The page size asked of a list.
        NEXT_LINK (ClassVar[str]): The pattern of the ``rel="next"`` link.
        UNAUTHORIZED_ACTION (ClassVar[str]): The action that sets the token.
        config (GitConfig): The Git configuration.
        store (CredentialStore): The store the token is read from.
        logger (Logger): Logger of the class.

    Notes:
        - **The token is read only from the store, and is never logged, quoted in an error or returned.**
        - Only ``http`` and ``https`` addresses are opened.
    """

    ADAPTER_ID: ClassVar[str] = "github"
    CREDENTIAL: ClassVar[CredentialName] = CredentialName.GITHUB
    PUBLIC_SITE: ClassVar[str] = "https://github.com"
    PUBLIC_API: ClassVar[str] = "https://api.github.com"
    PUBLIC_GRAPHQL: ClassVar[str] = "https://api.github.com/graphql"
    ENTERPRISE_API_PATH: ClassVar[str] = "/api/v3"
    ENTERPRISE_GRAPHQL_PATH: ClassVar[str] = "/api/graphql"
    API_VERSION: ClassVar[str] = "2022-11-28"
    TIMEOUT_S: ClassVar[int] = 30
    RETRY_LIMIT: ClassVar[int] = 3
    RETRY_WAIT_S_MAX: ClassVar[int] = 60
    DEFAULT_RETRY_WAIT_S: ClassVar[int] = 1
    PAGE_SIZE_ITEMS: ClassVar[int] = 100
    NEXT_LINK: ClassVar[str] = r'<([^>]+)>\s*;[^,]*rel="next"'
    UNAUTHORIZED_ACTION: ClassVar[str] = "Run hscaffold credentials set github, or set HSCAFFOLD_GITHUB_TOKEN."

    def __init__(
        self,
        config: GitConfig,
        store: Optional[CredentialStore] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create one client.

        Args:
            config (GitConfig): The Git configuration.
            store (Optional[CredentialStore]): The credential store, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.config = config
        self.store = store if store is not None else CredentialStore()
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
        self.logger.error("GitHub operation %s failed: %s.", operation, error_type.__name__)
        built: SEGitHostError = error_type(self.ADAPTER_ID, operation, cause, action)
        return built

    def _token(self, operation: str) -> str:
        """Read the token from the store.

        Args:
            operation (str): The operation that needs it.

        Returns:
            str: The token.

        Raises:
            SEGitHostUnauthorizedError: If the store has no token or its keyring fails.
        """
        self.logger.debug("Reading the %s token for %s.", self.ADAPTER_ID, operation)
        try:
            return self.store.read_token(self.CREDENTIAL).secret()
        except (SECredentialMissingError, SECredentialKeyringError) as error:
            raise self._unsupported(
                SEGitHostUnauthorizedError,
                operation,
                "No github token in HSCAFFOLD_GITHUB_TOKEN nor in the keyring.",
                self.UNAUTHORIZED_ACTION,
            ) from error

    def _host(self, url: str) -> str:
        """Return the scheme and host of an address.

        Args:
            url (str): The address.

        Returns:
            str: The address up to its port.
        """
        parts = urlsplit(url)
        self.logger.debug("Reading the host of %s.", parts.path)
        return f"{parts.scheme}://{parts.netloc}"

    def _detail(self, raw: bytes) -> str:
        """Read GitHub's message and first error message from an error body.

        Args:
            raw (bytes): The body.

        Returns:
            str: The message, followed by the first error message when there is one, or an empty text.
        """
        try:
            body: JsonValue = json.loads(raw.decode("utf-8")) if raw else None
        except ValueError:
            self.logger.debug("The error body is not JSON.")
            return ""
        if not isinstance(body, dict):
            return ""
        texts: List[str] = []
        message = body.get("message")
        if isinstance(message, str):
            texts.append(message)
        errors = body.get("errors")
        if isinstance(errors, list) and errors:
            first = errors[0]
            first_message = first.get("message") if isinstance(first, dict) else first
            if isinstance(first_message, str):
                texts.append(first_message)
        return ". ".join(text.rstrip(".") for text in texts)

    def _wait_s(self, status: int, headers: Message[str, str]) -> Optional[int]:
        """Say how long to wait when a status is a rate limit.

        Args:
            status (int): The HTTP status.
            headers (Message[str, str]): The response headers.

        Returns:
            Optional[int]: The seconds to wait, at most ``RETRY_WAIT_S_MAX``, or ``None`` if it is no rate limit.
        """
        retry_after = headers.get("Retry-After")
        remaining = headers.get("X-RateLimit-Remaining")
        if not (status == 429 or (status == 403 and (remaining == "0" or retry_after is not None))):
            return None
        wait_s = self.DEFAULT_RETRY_WAIT_S
        reset = headers.get("X-RateLimit-Reset")
        if retry_after is not None and retry_after.strip().isdigit():
            wait_s = int(retry_after.strip())
        elif reset is not None and reset.strip().isdigit():
            wait_s = int(reset.strip()) - int(time.time())
        bounded = max(0, min(wait_s, self.RETRY_WAIT_S_MAX))
        self.logger.debug("A rate limit asks for %d s, waiting %d s.", wait_s, bounded)
        return bounded

    def _failure(self, operation: str, method: str, url: str, error: HTTPError) -> NoReturn:
        """Raise the error of an HTTP status that ends the call.

        Args:
            operation (str): The operation that failed.
            method (str): The HTTP method.
            url (str): The address called.
            error (HTTPError): The HTTP error.

        Raises:
            SEGitHostNotFoundError: On a 404.
            SEGitHostUnreachableError: On a 5xx.
            SEGitHostUnauthorizedError: On a 401.
            SEGitHostRefusedError: On any other status.
        """
        status = error.code
        detail = self._detail(error.read())
        host = self._host(url)
        path = urlsplit(url).path
        self.logger.debug("GitHub answered %s %s with status %d.", method, path, status)
        if status == 404:
            raise self._unsupported(
                SEGitHostNotFoundError,
                operation,
                f"GitHub has nothing for {method} {path} at {host}.",
                "Check git.repository, git.site and the token scopes.",
            ) from error
        if status >= 500:
            raise self._unsupported(
                SEGitHostUnreachableError,
                operation,
                f"GitHub at {host} answered with status {status}.",
                "Try again later.",
            ) from error
        if status == 401:
            raise self._unsupported(
                SEGitHostUnauthorizedError,
                operation,
                "GitHub refused the github token.",
                self.UNAUTHORIZED_ACTION,
            ) from error
        cause = (
            f"GitHub refused the call with status {status}: {detail}."
            if detail
            else f"GitHub refused the call with status {status}."
        )
        raise self._unsupported(
            SEGitHostRefusedError, operation, cause, "Check the call, the token scopes and the repository settings."
        ) from error

    def _once(
        self, operation: str, method: str, url: str, body: Optional[JsonValue], token: str
    ) -> Union[HTTPError, Tuple[JsonValue, Message[str, str]]]:
        """Send one request and decode its answer.

        Args:
            operation (str): The operation that calls.
            method (str): The HTTP method.
            url (str): The address.
            body (Optional[JsonValue]): The JSON body, if any.
            token (str): The token.

        Returns:
            Union[HTTPError, Tuple[JsonValue, Message[str, str]]]: The HTTP error the host answered, or the decoded
            body (``None`` when empty) and the headers.

        Raises:
            SEGitHostUnreachableError: If the host cannot be reached or answers badly.
        """
        self.logger.debug("Sending %s %s.", method, urlsplit(url).path)
        headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": self.API_VERSION,
            "User-Agent": "hscaffold",
        }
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
            self.logger.debug("GitHub answered with status %d.", error.code)
            return error
        except (URLError, OSError, HTTPException) as error:
            raise self._unsupported(
                SEGitHostUnreachableError,
                operation,
                f"Cannot reach GitHub at {self._host(url)}: {type(error).__name__}.",
                "Check the network and git.site, then try again.",
            ) from error
        try:
            decoded: JsonValue = json.loads(raw.decode("utf-8")) if raw else None
        except ValueError as error:
            raise self._unsupported(
                SEGitHostRefusedError,
                operation,
                "The GitHub answer is not JSON.",
                "Check git.site and the GitHub API version, then try again.",
            ) from error
        return decoded, answered

    def _send(
        self, operation: str, method: str, url: str, body: Optional[JsonValue] = None
    ) -> Tuple[JsonValue, Message[str, str]]:
        """Send one request, retrying a rate limit a bounded number of times.

        Args:
            operation (str): The operation that calls.
            method (str): The HTTP method.
            url (str): The address.
            body (Optional[JsonValue]): The JSON body, if any.

        Returns:
            Tuple[JsonValue, Message[str, str]]: The decoded body and the response headers.

        Raises:
            SEGitHostUnreachableError: If the address is not an HTTP one.
            SEGitHostRateLimitedError: If the rate limit lasts through every retry.
            SEGitHostError: For any other failure of the call.
        """
        self.logger.debug("GitHub %s %s.", method, urlsplit(url).path)
        if urlsplit(url).scheme not in ("http", "https"):
            raise self._unsupported(
                SEGitHostUnreachableError,
                operation,
                "The GitHub address is not an http or https one.",
                "Set git.site to an http or https address.",
            )
        token = self._token(operation)
        retries = 0
        while True:
            outcome = self._once(operation, method, url, body, token)
            if not isinstance(outcome, HTTPError):
                return outcome
            error = outcome
            wait_s = self._wait_s(error.code, error.headers)
            if wait_s is None:
                self._failure(operation, method, url, error)
            if retries >= self.RETRY_LIMIT:
                raise self._unsupported(
                    SEGitHostRateLimitedError,
                    operation,
                    f"GitHub at {self._host(url)} still rate-limits the calls after {retries} retries.",
                    "Wait for the limit to reset, then try again.",
                ) from error
            retries += 1
            self.logger.info("Rate limited by GitHub, retry %d of %d in %d s.", retries, self.RETRY_LIMIT, wait_s)
            error.close()
            time.sleep(wait_s)

    def _url(self, path: str, query: Optional[Dict[str, str]]) -> str:
        """Build a REST address.

        Args:
            path (str): The path below the API address.
            query (Optional[Dict[str, str]]): The query parameters, if any.

        Returns:
            str: The address.
        """
        url = self.api_address + path
        self.logger.debug("Built the address of %s.", path)
        return f"{url}?{urlencode(query)}" if query else url

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def api_address(self) -> str:
        """Return the REST address of the configured site.

        Returns:
            str: The public API address, or the site's enterprise one.
        """
        self.logger.debug("Choosing the REST address.")
        site = self.config.site
        if site is None or site.rstrip("/") == self.PUBLIC_SITE:
            return self.PUBLIC_API
        return site.rstrip("/") + self.ENTERPRISE_API_PATH

    @property
    def graphql_address(self) -> str:
        """Return the GraphQL address of the configured site.

        Returns:
            str: The public GraphQL address, or the site's enterprise one.
        """
        self.logger.debug("Choosing the GraphQL address.")
        site = self.config.site
        if site is None or site.rstrip("/") == self.PUBLIC_SITE:
            return self.PUBLIC_GRAPHQL
        return site.rstrip("/") + self.ENTERPRISE_GRAPHQL_PATH

    def repository_path(self, operation: str) -> str:
        """Return the REST path of the configured repository.

        Args:
            operation (str): The operation that needs it.

        Returns:
            str: ``/repos/<owner>/<name>``.

        Raises:
            SEGitHostNotFoundError: If ``git.repository`` is not set.
        """
        self.logger.debug("Reading the repository for %s.", operation)
        if self.config.repository is None:
            raise self._unsupported(
                SEGitHostNotFoundError,
                operation,
                "The key git.repository is not set.",
                "Set git.repository to owner/name in harness.yaml.",
            )
        return "/repos/" + self.config.repository

    def call(
        self,
        operation: str,
        method: str,
        path: str,
        query: Optional[Dict[str, str]] = None,
        body: Optional[JsonValue] = None,
    ) -> JsonValue:
        """Make one REST call.

        Args:
            operation (str): The operation that calls.
            method (str): The HTTP method.
            path (str): The path below the API address.
            query (Optional[Dict[str, str]]): The query parameters, if any.
            body (Optional[JsonValue]): The JSON body, if any.

        Returns:
            JsonValue: The decoded answer, ``None`` for an empty one.
        """
        return self._send(operation, method, self._url(path, query), body)[0]

    def pages(self, operation: str, path: str, query: Optional[Dict[str, str]] = None) -> List[JsonValue]:
        """Read every page of a list.

        Args:
            operation (str): The operation that calls.
            path (str): The path below the API address.
            query (Optional[Dict[str, str]]): The query parameters, if any.

        Returns:
            List[JsonValue]: The items of every page.

        Raises:
            SEGitHostRefusedError: If a page is no list, or the next page is on another address.
        """
        self.logger.debug("Reading every page of %s for %s.", path, operation)
        asked = dict(query) if query else {}
        asked["per_page"] = str(self.PAGE_SIZE_ITEMS)
        url: Optional[str] = self._url(path, asked)
        items: List[JsonValue] = []
        while url is not None:
            body, headers = self._send(operation, "GET", url)
            if not isinstance(body, list):
                raise self._unsupported(
                    SEGitHostRefusedError,
                    operation,
                    "The GitHub answer is not a list.",
                    "Check git.site and the GitHub API version, then try again.",
                )
            items.extend(body)
            found = re.search(self.NEXT_LINK, headers.get("Link", ""))
            url = found.group(1) if found else None
            if url is not None and not url.startswith(self.api_address + "/"):
                raise self._unsupported(
                    SEGitHostRefusedError,
                    operation,
                    "The next page is not under the GitHub address.",
                    "Check git.site, then try again.",
                )
        return items

    def graphql(self, operation: str, query: str, variables: Dict[str, JsonValue]) -> JsonValue:
        """Make one GraphQL call.

        Args:
            operation (str): The operation that calls.
            query (str): The GraphQL document.
            variables (Dict[str, JsonValue]): Its variables.

        Returns:
            JsonValue: The ``data`` of the answer.

        Raises:
            SEGitHostRefusedError: If the answer holds errors or no data.
        """
        self.logger.debug("Calling GraphQL for %s.", operation)
        payload: JsonValue = {"query": query, "variables": variables}
        body = self._send(operation, "POST", self.graphql_address, payload)[0]
        if not isinstance(body, dict):
            raise self._unsupported(
                SEGitHostRefusedError,
                operation,
                "The GitHub answer is not an object.",
                "Check git.site and the GitHub API version, then try again.",
            )
        errors = body.get("errors")
        if isinstance(errors, list) and errors:
            first = errors[0]
            message = first.get("message") if isinstance(first, dict) else None
            raise self._unsupported(
                SEGitHostRefusedError,
                operation,
                f"GitHub refused the query: {str(message).rstrip('.')}.",
                "Check the query and the token scopes.",
            )
        return body.get("data")

    def user(self, operation: str) -> Tuple[JsonValue, List[str]]:
        """Read the authenticated user and the scopes of the token.

        Args:
            operation (str): The operation that calls.

        Returns:
            Tuple[JsonValue, List[str]]: The user and the scopes, empty when the header is absent.
        """
        self.logger.debug("Reading the user for %s.", operation)
        body, headers = self._send(operation, "GET", self._url("/user", None))
        header = headers.get("X-OAuth-Scopes", "")
        return body, [scope.strip() for scope in header.split(",") if scope.strip()]

from __future__ import annotations

# Standard library imports
import json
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
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostError,
    SEGitHostNotFoundError,
    SEGitHostRateLimitedError,
    SEGitHostRefusedError,
    SEGitHostUnauthorizedError,
    SEGitHostUnreachableError,
)


class BitbucketApi:
    """Make calls to the Bitbucket Cloud REST API 2.0 with the standard library, using the store's token.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter, as the errors name it.
        SITE (ClassVar[str]): The address of the Bitbucket Cloud API.
        SCOPES_HEADER (ClassVar[str]): The response header that lists the scopes of the token.
        RETRY_WAIT_S (ClassVar[float]): The wait after a 429 with no ``Retry-After``, in seconds.
        RETRY_WAIT_S_MAX (ClassVar[float]): The longest wait before a retry, in seconds.
        UNAUTHORIZED_ACTION (ClassVar[str]): The action that sets the token.
        repository (Optional[str]): The repository, ``<workspace>/<repository-slug>``.
        site (str): The API address, with no trailing ``/``.
        store (CredentialStore): The store the token is read from.
        timeout_s (float): The timeout of one call, in seconds.
        attempts (int): The most tries of one call when the host rate-limits it.
        token (Optional[str]): The token, read on the first call.
        logger (Logger): Logger of the class.

    Notes:
        - **The token is read only from the store, and is never logged, quoted in an error or returned.**
        - Only ``http`` and ``https`` addresses are opened.
    """

    ADAPTER_ID: ClassVar[str] = "bitbucket"
    SITE: ClassVar[str] = "https://api.bitbucket.org/2.0"
    SCOPES_HEADER: ClassVar[str] = "X-OAuth-Scopes"
    RETRY_WAIT_S: ClassVar[float] = 1.0
    RETRY_WAIT_S_MAX: ClassVar[float] = 60.0
    UNAUTHORIZED_ACTION: ClassVar[str] = "Run hscaffold credentials set bitbucket, or set HSCAFFOLD_BITBUCKET_TOKEN."

    def __init__(
        self,
        repository: Optional[str] = None,
        site: Optional[str] = None,
        store: Optional[CredentialStore] = None,
        timeout_s: float = 30.0,
        attempts: int = 3,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create one client.

        Args:
            repository (Optional[str]): The repository, ``<workspace>/<repository-slug>``.
            site (Optional[str]): The API address, ``SITE`` when ``None``.
            store (Optional[CredentialStore]): The credential store, a default one when ``None``.
            timeout_s (float): The timeout of one call, in seconds.
            attempts (int): The most tries of one call.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.repository = repository
        self.site = (site if site else self.SITE).rstrip("/")
        self.store = store if store is not None else CredentialStore()
        self.timeout_s = timeout_s
        self.attempts = attempts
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
        self.logger.error("Bitbucket operation %s failed: %s.", operation, error_type.__name__)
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
        try:
            self.token = self.store.read_token(CredentialName.BITBUCKET).secret()
        except (SECredentialMissingError, SECredentialKeyringError) as error:
            raise self._unsupported(
                SEGitHostUnauthorizedError,
                operation,
                "No bitbucket token in HSCAFFOLD_BITBUCKET_TOKEN nor in the keyring.",
                self.UNAUTHORIZED_ACTION,
            ) from error
        return self.token

    def _detail(self, raw: bytes) -> str:
        """Read the message of an error body.

        Args:
            raw (bytes): The body.

        Returns:
            str: The ``error.message`` of the body, or an empty text.
        """
        try:
            body: JsonValue = json.loads(raw.decode("utf-8")) if raw else None
        except ValueError:
            self.logger.debug("The error body is not JSON.")
            return ""
        if not isinstance(body, dict):
            return ""
        detail = body.get("error")
        message = detail.get("message") if isinstance(detail, dict) else None
        return message.strip().rstrip(".") if isinstance(message, str) else ""

    def _wait_s(self, headers: Message[str, str]) -> float:
        """Say how long to wait after a rate limit.

        Args:
            headers (Message[str, str]): The response headers.

        Returns:
            float: The ``Retry-After`` seconds, or ``RETRY_WAIT_S``, at most ``RETRY_WAIT_S_MAX``.
        """
        wait_s = self.RETRY_WAIT_S
        retry_after = headers.get("Retry-After")
        if retry_after is not None:
            try:
                wait_s = float(retry_after.strip())
            except ValueError:
                self.logger.debug("The Retry-After header is not a number.")
        bounded = max(0.0, min(wait_s, self.RETRY_WAIT_S_MAX))
        self.logger.debug("A rate limit asks for %s s, waiting %s s.", wait_s, bounded)
        return bounded

    def _failure(self, operation: str, method: str, url: str, error: HTTPError) -> NoReturn:
        """Raise the error of an HTTP status that ends the call.

        Args:
            operation (str): The operation that failed.
            method (str): The HTTP method.
            url (str): The address called.
            error (HTTPError): The HTTP error.

        Raises:
            SEGitHostUnauthorizedError: On a 401 or a 403.
            SEGitHostNotFoundError: On a 404.
            SEGitHostUnreachableError: On a 5xx.
            SEGitHostRefusedError: On any other status.
        """
        status = error.code
        detail = self._detail(error.read())
        path = urlsplit(url).path
        self.logger.debug("Bitbucket answered %s %s with status %d.", method, path, status)
        if status in (401, 403):
            raise self._unsupported(
                SEGitHostUnauthorizedError,
                operation,
                f"Bitbucket refused the bitbucket token with status {status}.",
                self.UNAUTHORIZED_ACTION,
            ) from error
        if status == 404:
            raise self._unsupported(
                SEGitHostNotFoundError,
                operation,
                f"Bitbucket has nothing for {method} {path}.",
                "Check git.repository, git.site and the token scopes.",
            ) from error
        if status >= 500:
            raise self._unsupported(
                SEGitHostUnreachableError,
                operation,
                f"Bitbucket answered with status {status}.",
                "Try again later.",
            ) from error
        cause = (
            f"Bitbucket refused the call with status {status}: {detail}."
            if detail
            else f"Bitbucket refused the call with status {status}."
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
            SEGitHostUnreachableError: If the host cannot be reached.
            SEGitHostRefusedError: If the answer is not JSON.
        """
        self.logger.debug("Sending %s %s.", method, urlsplit(url).path)
        headers = {
            "Accept": "application/json",
            "Authorization": f"Bearer {token}",
            "User-Agent": "hscaffold",
        }
        data: Optional[bytes] = None
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        request = Request(url, data=data, headers=headers, method=method)  # noqa: S310
        try:
            with urlopen(request, timeout=self.timeout_s) as response:  # noqa: S310
                raw = response.read()
                answered = response.headers
        except HTTPError as error:
            self.logger.debug("Bitbucket answered with status %d.", error.code)
            return error
        except (URLError, OSError, HTTPException) as error:
            raise self._unsupported(
                SEGitHostUnreachableError,
                operation,
                f"Cannot reach Bitbucket: {type(error).__name__}.",
                "Check the network and git.site, then try again.",
            ) from error
        try:
            decoded: JsonValue = json.loads(raw.decode("utf-8")) if raw else None
        except ValueError as error:
            raise self._unsupported(
                SEGitHostRefusedError,
                operation,
                "The Bitbucket answer is not JSON.",
                "Check git.site, then try again.",
            ) from error
        return decoded, answered

    def _send(
        self, operation: str, method: str, url: str, body: Optional[JsonValue] = None
    ) -> Tuple[JsonValue, Message[str, str]]:
        """Send one request, trying again after a rate limit, at most ``attempts`` tries in all.

        Args:
            operation (str): The operation that calls.
            method (str): The HTTP method.
            url (str): The address.
            body (Optional[JsonValue]): The JSON body, if any.

        Returns:
            Tuple[JsonValue, Message[str, str]]: The decoded body and the response headers.

        Raises:
            SEGitHostUnreachableError: If the address is not an HTTP one.
            SEGitHostRateLimitedError: If the rate limit lasts through every try.
            SEGitHostError: For any other failure of the call.
        """
        self.logger.debug("Bitbucket %s %s.", method, urlsplit(url).path)
        if urlsplit(url).scheme not in ("http", "https"):
            raise self._unsupported(
                SEGitHostUnreachableError,
                operation,
                "The Bitbucket address is not an http or https one.",
                "Set git.site to an http or https address.",
            )
        token = self._token(operation)
        tries = 0
        while True:
            tries += 1
            outcome = self._once(operation, method, url, body, token)
            if not isinstance(outcome, HTTPError):
                return outcome
            error = outcome
            if error.code != 429:
                self._failure(operation, method, url, error)
            if tries >= self.attempts:
                raise self._unsupported(
                    SEGitHostRateLimitedError,
                    operation,
                    f"Bitbucket still rate-limits the calls after {tries} tries.",
                    "Wait for the limit to reset, then try again.",
                ) from error
            wait_s = self._wait_s(error.headers)
            self.logger.info("Rate limited by Bitbucket, try %d of %d in %s s.", tries + 1, self.attempts, wait_s)
            error.close()
            time.sleep(wait_s)

    def _url(self, path: str, query: Optional[Dict[str, str]]) -> str:
        """Build an address.

        Args:
            path (str): The path below the site.
            query (Optional[Dict[str, str]]): The query parameters, if any.

        Returns:
            str: The address.
        """
        url = self.site + path
        self.logger.debug("Built the address of %s.", path)
        return f"{url}?{urlencode(query)}" if query else url

    ############################
    # Publicly Exposed Methods #
    ############################

    def repository_path(self, operation: str, suffix: str) -> str:
        """Build the path of the repository, and of a resource below it.

        Args:
            operation (str): The operation that asks.
            suffix (str): The path below the repository, empty for the repository itself.

        Returns:
            str: ``/repositories/<workspace>/<slug>``, then ``/`` and the suffix when there is one.

        Raises:
            SEGitHostNotFoundError: If the repository is not ``<workspace>/<slug>``.
        """
        parts = self.repository.split("/") if self.repository else []
        if len(parts) != 2 or not parts[0].strip() or not parts[1].strip():
            raise self._unsupported(
                SEGitHostNotFoundError,
                operation,
                "The repository is not set as <workspace>/<repository-slug>.",
                "Set git.repository to <workspace>/<repository-slug>.",
            )
        path = f"/repositories/{parts[0].strip()}/{parts[1].strip()}"
        self.logger.debug("Built the repository path for %s.", operation)
        return f"{path}/{suffix}" if suffix else path

    def request(
        self,
        operation: str,
        method: str,
        path: str,
        query: Optional[Dict[str, str]] = None,
        body: Optional[JsonValue] = None,
    ) -> JsonValue:
        """Make one call to the site.

        Args:
            operation (str): The operation that calls.
            method (str): The HTTP method.
            path (str): The path below the site.
            query (Optional[Dict[str, str]]): The query parameters, if any.
            body (Optional[JsonValue]): The JSON body, if any.

        Returns:
            JsonValue: The parsed answer, ``None`` when it is empty.
        """
        self.logger.debug("Requesting %s for %s.", method, operation)
        decoded, _ = self._send(operation, method, self._url(path, query), body)
        return decoded

    def pages(self, operation: str, path: str, query: Optional[Dict[str, str]] = None) -> List[JsonValue]:
        """Read a list, following the ``next`` address of each page.

        Args:
            operation (str): The operation that calls.
            path (str): The path below the site.
            query (Optional[Dict[str, str]]): The query parameters of the first page, if any.

        Returns:
            List[JsonValue]: The ``values`` of every page, in order.

        Raises:
            SEGitHostRefusedError: When a ``next`` address is not under the site, so the token is never sent there.
        """
        values: List[JsonValue] = []
        url: Optional[str] = self._url(path, query)
        while url:
            page, _ = self._send(operation, "GET", url)
            url = None
            if isinstance(page, dict):
                found = page.get("values")
                if isinstance(found, list):
                    values.extend(found)
                following = page.get("next")
                url = following if isinstance(following, str) and following else None
                if url is not None and not url.startswith(self.site + "/"):
                    self.logger.warning("Refused a next page outside the Bitbucket address for %s.", operation)
                    raise self._unsupported(
                        SEGitHostRefusedError,
                        operation,
                        "The next page is not under the Bitbucket address.",
                        "Check git.site, then try again.",
                    )
        self.logger.debug("Read %d values for %s.", len(values), operation)
        return values

    def scopes(self, operation: str) -> Tuple[JsonValue, List[str]]:
        """Read the current user and the scopes of the token.

        Args:
            operation (str): The operation that calls.

        Returns:
            Tuple[JsonValue, List[str]]: The answer of ``/user`` and the scopes of the ``SCOPES_HEADER`` header.
        """
        decoded, headers = self._send(operation, "GET", self._url("/user", None))
        header = headers.get(self.SCOPES_HEADER) or ""
        found = [scope.strip() for scope in header.split(",") if scope.strip()]
        self.logger.debug("The token has %d scopes.", len(found))
        return decoded, found

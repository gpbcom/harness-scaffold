from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, NoReturn, Optional, Tuple
from urllib.parse import urlencode, urlsplit

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.http.client import HttpClient
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostError,
    SEGitHostNotFoundError,
    SEGitHostRateLimitedError,
    SEGitHostRefusedError,
    SEGitHostUnauthorizedError,
    SEGitHostUnreachableError,
)


class GitHostClient(HttpClient[SEGitHostError]):
    """Base class of the HTTP clients of the Git hosts: JSON calls, their errors and the account of the token.

    Attributes:
        USER_AGENT (ClassVar[str]): The ``User-Agent`` header.
        SCOPES_HEADER (ClassVar[str]): The header that lists the scopes of the token, in lower case.
        DENIED_STATUSES (ClassVar[Tuple[int, ...]]): The statuses that refuse the token.
        DENIED_CAUSE (ClassVar[str]): The cause of a refused token.
        NOT_FOUND_CAUSE (ClassVar[str]): The cause of a missing resource.
        FAILED_CAUSE (ClassVar[str]): The cause of a failure of the host.
        UNREACHABLE_ACTION (ClassVar[str]): What a person does about a request with no answer.
        NOT_JSON_ACTION (ClassVar[str]): What a person does about an answer that is not JSON.
        UPLOAD_HOSTS (ClassVar[Tuple[str, ...]]): The host names, besides the one of the REST API, that may receive an
            upload with the token.
        RATE_LIMITED (Type[SEGitHostError]): The error of a rate limit that outlasts the retries.
        REFUSED (Type[SEGitHostError]): The error of a refused call.
        UNAUTHORIZED (Type[SEGitHostError]): The error of a missing or refused token.
        UNREACHABLE (Type[SEGitHostError]): The error of a host that does not answer.
        api_address (str): The address of the REST API, without a trailing slash.
        logger (Logger): Logger of the client.

    Notes:
        - Only ``http`` and ``https`` addresses are opened.
    """

    USER_AGENT: ClassVar[str] = "hscaffold"
    SCOPES_HEADER: ClassVar[str] = "x-oauth-scopes"
    DENIED_STATUSES: ClassVar[Tuple[int, ...]] = (401,)
    DENIED_CAUSE: ClassVar[str] = "{service} refused the {credential} token with status {status}."
    NOT_FOUND_CAUSE: ClassVar[str] = "{service} has nothing for {method} {path}."
    FAILED_CAUSE: ClassVar[str] = "{service} answered with status {status}."
    UNREACHABLE_ACTION: ClassVar[str] = "Check the network and git.site, then try again."
    NOT_JSON_ACTION: ClassVar[str] = "Check git.site, then try again."
    UPLOAD_HOSTS: ClassVar[Tuple[str, ...]] = ()
    RATE_LIMITED = SEGitHostRateLimitedError
    REFUSED = SEGitHostRefusedError
    UNAUTHORIZED = SEGitHostUnauthorizedError
    UNREACHABLE = SEGitHostUnreachableError

    def __init__(
        self,
        address: str,
        api_address: str,
        store: Optional[CredentialStore] = None,
        timeout_s: Optional[float] = None,
        retries_max: Optional[int] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the client, which makes no call and reads no credential.

        Args:
            address (str): The address of the host, which the errors name.
            api_address (str): The address of the REST API.
            store (Optional[CredentialStore]): The credential store, a default one when ``None``.
            timeout_s (Optional[float]): The timeout of a request in seconds, ``TIMEOUT_S`` when ``None``.
            retries_max (Optional[int]): The number of retries, ``RETRIES_MAX`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(address, store, timeout_s, retries_max)
        self.api_address = api_address.rstrip("/")
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _headers(self, token: str) -> Dict[str, str]:
        """Return the headers of every request.

        Args:
            token (str): The token.

        Returns:
            Dict[str, str]: The headers.
        """
        return {"Accept": "application/json", "Authorization": f"Bearer {token}", "User-Agent": self.USER_AGENT}

    def _url(self, path: str, query: Optional[Dict[str, str]] = None) -> str:
        """Return the address of one path of the REST API.

        Args:
            path (str): The path, starting with ``/``.
            query (Optional[Dict[str, str]]): The query string, if any.

        Returns:
            str: The address.
        """
        self.logger.debug("Building the address of %s.", path)
        url = self.api_address + path
        return f"{url}?{urlencode(query)}" if query else url

    def _next_url(self, operation: str, url: Optional[str]) -> Optional[str]:
        """Check that the next page a list names is on the host, as the token is sent with the request.

        Args:
            operation (str): The operation the errors name.
            url (Optional[str]): The address of the next page, ``None`` after the last one.

        Returns:
            Optional[str]: The same address.

        Raises:
            SEGitHostRefusedError: If the address is not under the one of the REST API.
        """
        self.logger.debug("Reading the address of the next page for %s.", operation)
        if url is not None and not url.startswith(self.api_address + "/"):
            raise self._unsupported(
                SEGitHostRefusedError,
                operation,
                f"The next page is not under the {self.SERVICE} address.",
                "Check git.site, then try again.",
            )
        return url

    def _upload_host(self, operation: str, url: str) -> str:
        """Check that an upload address may receive the token, and return its host.

        Args:
            operation (str): The operation the errors name.
            url (str): The absolute address of the upload.

        Returns:
            str: The host name, in lower case.

        Raises:
            SEGitHostRefusedError: If the scheme is not the one of the REST API, or the host is neither the one of the
                REST API nor one of ``UPLOAD_HOSTS``.

        Notes:
            - **An address with a user before its host is refused,** as two parsers may not read the same host in it.
        """
        api = urlsplit(self.api_address)
        try:
            target = urlsplit(url)
            host = target.hostname
            port = target.port
        except ValueError:
            self.logger.debug("The upload address of %s cannot be read.", operation)
        else:
            allowed = {api.hostname, *(name.lower() for name in self.UPLOAD_HOSTS)}
            same_scheme = target.scheme == api.scheme and target.scheme in ("http", "https")
            if same_scheme and "@" not in target.netloc and host and host in allowed:
                self.logger.debug("The upload of %s may go to %s, port %s.", operation, host, port)
                return host
        raise self._unsupported(
            SEGitHostRefusedError,
            operation,
            f"The upload address is not one that may receive the {self.SERVICE} token.",
            "Check git.site, then try again.",
        )

    def _detail(self, body: JsonValue, status: int) -> str:
        """Return what the body of a refusal says.

        Args:
            body (JsonValue): The parsed body, ``None`` when it is not JSON.
            status (int): The HTTP status.

        Returns:
            str: The detail without its full stop, or an empty string when the body says nothing.
        """
        return ""

    def _failure(self, operation: str, method: str, url: str, status: int, body: JsonValue) -> NoReturn:
        """Raise the error of an answer that is no success.

        Args:
            operation (str): The operation the errors name.
            method (str): The HTTP method.
            url (str): The address of the request.
            status (int): The HTTP status.
            body (JsonValue): The parsed body, ``None`` when it is not JSON.

        Raises:
            SEGitHostUnauthorizedError: If the token is refused.
            SEGitHostNotFoundError: If the host has no such resource.
            SEGitHostUnreachableError: If the host itself fails.
            SEGitHostRefusedError: If the host refuses the call for any other reason.
        """
        path = urlsplit(url).path
        plain = url.partition("?")[0]
        resource = plain[len(self.api_address) :] if plain.startswith(self.api_address + "/") else path
        self.logger.debug("%s answered %s %s with status %d.", self.SERVICE, method, path, status)
        if status in self.DENIED_STATUSES:
            raise self._unsupported(
                SEGitHostUnauthorizedError,
                operation,
                self._text(self.DENIED_CAUSE, operation, status=status),
                self._text(self.CREDENTIAL_ACTION, operation),
            )
        if status == 404:
            raise self._unsupported(
                SEGitHostNotFoundError,
                operation,
                self._text(self.NOT_FOUND_CAUSE, operation, method=method, path=path, resource=resource),
                "Check git.repository, git.site and the token scopes.",
            )
        if status >= 500:
            raise self._unsupported(
                SEGitHostUnreachableError,
                operation,
                self._text(self.FAILED_CAUSE, operation, status=status),
                "Try again later.",
            )
        detail = self._detail(body, status)
        raise self._unsupported(
            SEGitHostRefusedError,
            operation,
            f"{self.SERVICE} refused the call with status {status}" + (f": {detail}." if detail else "."),
            "Check the call, the token scopes and the repository settings.",
        )

    async def _call(
        self, operation: str, method: str, url: str, body: Optional[JsonValue] = None
    ) -> Tuple[JsonValue, Dict[str, str]]:
        """Send one JSON request and read its answer.

        Args:
            operation (str): The operation the errors name.
            method (str): The HTTP method.
            url (str): The address.
            body (Optional[JsonValue]): The JSON body, if any.

        Returns:
            Tuple[JsonValue, Dict[str, str]]: The parsed answer and its headers, with lower-case names.

        Raises:
            SEGitHostUnreachableError: If the address is not an ``http`` or ``https`` one.
        """
        self.logger.debug("%s %s %s.", self.SERVICE, method, urlsplit(url).path)
        if urlsplit(url).scheme not in ("http", "https"):
            raise self._unsupported(
                SEGitHostUnreachableError,
                operation,
                f"The {self.SERVICE} address is not an http or https one.",
                "Set git.site to an http or https address.",
            )
        headers = self._headers(self._token(operation))
        data: Optional[bytes] = None
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        status, answered, raw = await self._send_async(operation, method, url, headers, data)
        if not 200 <= status < 300:
            self._failure(operation, method, url, status, self._loaded(raw))
        return self._decoded(operation, status, raw), answered

    ############################
    # Publicly Exposed Methods #
    ############################

    async def request(
        self,
        operation: str,
        method: str,
        path: str,
        query: Optional[Dict[str, str]] = None,
        body: Optional[JsonValue] = None,
    ) -> JsonValue:
        """Send one request to the REST API.

        Args:
            operation (str): The operation of the adapter interface that the errors name.
            method (str): The HTTP method.
            path (str): The path, starting with ``/``.
            query (Optional[Dict[str, str]]): The query string, if any.
            body (Optional[JsonValue]): The JSON body, if any.

        Returns:
            JsonValue: The parsed answer, ``None`` for an empty one.
        """
        return (await self._call(operation, method, self._url(path, query), body))[0]

    async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue:
        """Send bytes, such as a release asset, with the token to an absolute address.

        Args:
            operation (str): The operation of the adapter interface that the errors name.
            method (str): The HTTP method, ``POST`` or ``PUT``.
            url (str): The address, of the host of the REST API or of one of ``UPLOAD_HOSTS``.
            content_type (str): The ``Content-Type`` of the bytes.
            data (bytes): The bytes.

        Returns:
            JsonValue: The parsed answer, ``None`` for an empty one.
        """
        host = self._upload_host(operation, url)
        self.logger.debug("Uploading for %s: %s to %s, %d bytes.", operation, method, host, len(data))
        headers = {**self._headers(self._token(operation)), "Content-Type": content_type}
        status, _, raw = await self._send_async(operation, method, url, headers, data)
        if not 200 <= status < 300:
            self._failure(operation, method, url, status, self._loaded(raw))
        answer = self._decoded(operation, status, raw)
        self.logger.info("Uploaded for %s: %s to %s, %d bytes.", operation, method, host, len(data))
        return answer

    async def user(self, operation: str) -> Tuple[JsonValue, List[str]]:
        """Read the account of the token and the scopes the host lists for it.

        Args:
            operation (str): The operation the errors name.

        Returns:
            Tuple[JsonValue, List[str]]: The account, and the scopes, none when the host lists none.
        """
        body, headers = await self._call(operation, "GET", self._url("/user"))
        scopes = [scope.strip() for scope in headers.get(self.SCOPES_HEADER, "").split(",") if scope.strip()]
        self.logger.debug("The token has %d scopes.", len(scopes))
        return body, scopes

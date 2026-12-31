from __future__ import annotations

# Standard library imports
import re
import time
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple
from urllib.parse import urlsplit

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.http.git import GitHostClient
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.git.exception import SEGitHostNotFoundError, SEGitHostRefusedError


class GitHubClient(GitHostClient):
    """Make REST and GraphQL calls to GitHub with the standard library, using the store's token.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter, as the errors name it.
        SERVICE (ClassVar[str]): The name of the host, as a person reads it.
        CREDENTIAL (ClassVar[CredentialName]): The credential that holds the token.
        PUBLIC_SITE (ClassVar[str]): The address of public GitHub.
        PUBLIC_API (ClassVar[str]): The REST address of public GitHub.
        PUBLIC_GRAPHQL (ClassVar[str]): The GraphQL address of public GitHub.
        ENTERPRISE_API_PATH (ClassVar[str]): The REST path below an enterprise site.
        ENTERPRISE_GRAPHQL_PATH (ClassVar[str]): The GraphQL path below an enterprise site.
        API_VERSION (ClassVar[str]): The REST API version sent in each call.
        UPLOAD_HOSTS (ClassVar[Tuple[str, ...]]): The host of public GitHub that receives the release files.
        PAGE_SIZE_ITEMS (ClassVar[int]): The page size asked of a list.
        NEXT_LINK (ClassVar[str]): The pattern of the ``rel="next"`` link.
        DENIED_CAUSE (ClassVar[str]): The cause of a refused token.
        NOT_FOUND_CAUSE (ClassVar[str]): The cause of a missing resource.
        FAILED_CAUSE (ClassVar[str]): The cause of a failure of the host.
        UNREACHABLE_CAUSE (ClassVar[str]): The cause of a request with no answer.
        RATE_CAUSE (ClassVar[str]): The cause of a rate limit that outlasts the retries.
        NOT_JSON_ACTION (ClassVar[str]): What a person does about an answer that is not the one expected.
        config (GitConfig): The Git configuration.
        graphql_address (str): The address of the GraphQL API.
        logger (Logger): Logger of the class.

    Notes:
        - **The token is read only from the store, and is never logged, quoted in an error or returned.**
    """

    ADAPTER_ID: ClassVar[str] = "github"
    SERVICE: ClassVar[str] = "GitHub"
    CREDENTIAL: ClassVar[CredentialName] = CredentialName.GITHUB
    PUBLIC_SITE: ClassVar[str] = "https://github.com"
    PUBLIC_API: ClassVar[str] = "https://api.github.com"
    PUBLIC_GRAPHQL: ClassVar[str] = "https://api.github.com/graphql"
    ENTERPRISE_API_PATH: ClassVar[str] = "/api/v3"
    ENTERPRISE_GRAPHQL_PATH: ClassVar[str] = "/api/graphql"
    API_VERSION: ClassVar[str] = "2022-11-28"
    UPLOAD_HOSTS: ClassVar[Tuple[str, ...]] = ("uploads.github.com",)
    PAGE_SIZE_ITEMS: ClassVar[int] = 100
    NEXT_LINK: ClassVar[str] = r'<([^>]+)>\s*;[^,]*rel="next"'
    DENIED_CAUSE: ClassVar[str] = "GitHub refused the github token."
    NOT_FOUND_CAUSE: ClassVar[str] = "GitHub has nothing for {method} {path} at {address}."
    FAILED_CAUSE: ClassVar[str] = "GitHub at {address} answered with status {status}."
    UNREACHABLE_CAUSE: ClassVar[str] = "Cannot reach GitHub at {address}: {problem}."
    RATE_CAUSE: ClassVar[str] = "GitHub at {address} still rate-limits the calls after {retries} retries."
    NOT_JSON_ACTION: ClassVar[str] = "Check git.site and the GitHub API version, then try again."

    def __init__(
        self,
        config: GitConfig,
        store: Optional[CredentialStore] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create one client, for public GitHub or for the enterprise site of the configuration.

        Args:
            config (GitConfig): The Git configuration.
            store (Optional[CredentialStore]): The credential store, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        site = (config.site or self.PUBLIC_SITE).rstrip("/")
        public = site == self.PUBLIC_SITE
        api_address = self.PUBLIC_API if public else site + self.ENTERPRISE_API_PATH
        parts = urlsplit(api_address)
        super().__init__(f"{parts.scheme}://{parts.netloc}", api_address, store)
        self.config = config
        self.graphql_address = self.PUBLIC_GRAPHQL if public else site + self.ENTERPRISE_GRAPHQL_PATH
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _headers(self, token: str) -> Dict[str, str]:
        """Return the headers of every request, with the version of the API.

        Args:
            token (str): The token.

        Returns:
            Dict[str, str]: The headers.
        """
        return {
            **super()._headers(token),
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": self.API_VERSION,
        }

    def _upload_host(self, operation: str, url: str) -> str:
        """Check that an upload address may receive the token, and return its host.

        Args:
            operation (str): The operation the errors name.
            url (str): The absolute address of the upload.

        Returns:
            str: The host name, in lower case.

        Raises:
            SEGitHostRefusedError: If the address may not receive the token.

        Notes:
            - **The token of an enterprise site is never sent to the hosts of public GitHub.**
        """
        host = super()._upload_host(operation, url)
        if host in self.UPLOAD_HOSTS and self.api_address != self.PUBLIC_API:
            raise self._unsupported(
                SEGitHostRefusedError,
                operation,
                "The upload address of an enterprise site is on public GitHub.",
                "Check git.site, then try again.",
            )
        self.logger.debug("The upload of %s goes to %s.", operation, host)
        return host

    def _detail(self, body: JsonValue, status: int) -> str:
        """Return GitHub's message and the first error message of a refusal.

        Args:
            body (JsonValue): The parsed body, ``None`` when it is not JSON.
            status (int): The HTTP status.

        Returns:
            str: The message, followed by the first error message when there is one, or an empty text.
        """
        if not isinstance(body, dict):
            self.logger.debug("The answer of status %d has no detail.", status)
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

    def _wait_s(self, status: int, headers: Dict[str, str], raw: bytes, retries: int) -> Optional[float]:
        """Return the wait a rate limit asks for, or ``None`` when the answer is no rate limit.

        Args:
            status (int): The HTTP status.
            headers (Dict[str, str]): The headers of the answer, with lower-case names.
            raw (bytes): The body of the answer.
            retries (int): The number of retries already made.

        Returns:
            Optional[float]: The wait in seconds, ``None`` for any other answer.

        Notes:
            - A 403 is a rate limit when no call remains or when it asks to wait.
            - Without a ``Retry-After`` header, the wait lasts until the limit resets.
        """
        retry_after = headers.get("retry-after")
        exhausted = headers.get("x-ratelimit-remaining") == "0" or retry_after is not None
        if not (status == 429 or (status == 403 and exhausted)):
            return None
        reset = headers.get("x-ratelimit-reset", "").strip()
        otherwise_s = float(int(reset) - int(time.time())) if reset.isdigit() else self.retry_wait_s
        self.logger.debug("GitHub rate-limits the calls with status %d.", status)
        return self._asked_wait_s(headers, otherwise_s)

    ############################
    # Publicly Exposed Methods #
    ############################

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

    async def pages(self, operation: str, path: str, query: Optional[Dict[str, str]] = None) -> List[JsonValue]:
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
            body, headers = await self._call(operation, "GET", url)
            if not isinstance(body, list):
                raise self._unsupported(
                    SEGitHostRefusedError,
                    operation,
                    "The GitHub answer is not a list.",
                    self.NOT_JSON_ACTION,
                )
            items.extend(body)
            found = re.search(self.NEXT_LINK, headers.get("link", ""))
            url = self._next_url(operation, found.group(1) if found else None)
        return items

    async def graphql(self, operation: str, query: str, variables: Dict[str, JsonValue]) -> JsonValue:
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
        body = (await self._call(operation, "POST", self.graphql_address, payload))[0]
        if not isinstance(body, dict):
            raise self._unsupported(
                SEGitHostRefusedError,
                operation,
                "The GitHub answer is not an object.",
                self.NOT_JSON_ACTION,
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

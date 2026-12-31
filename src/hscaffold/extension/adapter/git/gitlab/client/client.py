from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, NoReturn, Optional
from urllib.parse import quote

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.http.git import GitHostClient
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.git.exception import SEGitHostRefusedError, SEGitHostUnauthorizedError


class GitLabApi(GitHostClient):
    """Make calls to the GitLab REST API v4 with the standard library, using the token of the credential store.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter, as the errors name it.
        SERVICE (ClassVar[str]): The name of the host, as a person reads it.
        CREDENTIAL (ClassVar[CredentialName]): The credential the token is read from.
        DEFAULT_SITE (ClassVar[str]): The site used when ``git.site`` is not set.
        API_PATH (ClassVar[str]): The path of the API below the site.
        TOKEN_HEADER (ClassVar[str]): The request header that carries the token.
        PAGE_SIZE_ITEMS (ClassVar[int]): The number of items asked for in each page.
        NOT_FOUND_CAUSE (ClassVar[str]): The cause of a missing resource.
        FAILED_CAUSE (ClassVar[str]): The cause of a failure of the host.
        UNREACHABLE_CAUSE (ClassVar[str]): The cause of a request with no answer.
        repository (Optional[str]): The repository, ``group/project``.
        logger (Logger): Logger of the class.

    Notes:
        - **The token is sent only in the ``PRIVATE-TOKEN`` header, and is never logged, quoted in an error or put
          in an address.**
    """

    ADAPTER_ID: ClassVar[str] = "gitlab"
    SERVICE: ClassVar[str] = "GitLab"
    CREDENTIAL: ClassVar[CredentialName] = CredentialName.GITLAB
    DEFAULT_SITE: ClassVar[str] = "https://gitlab.com"
    API_PATH: ClassVar[str] = "/api/v4"
    TOKEN_HEADER: ClassVar[str] = "PRIVATE-TOKEN"
    PAGE_SIZE_ITEMS: ClassVar[int] = 100
    NOT_FOUND_CAUSE: ClassVar[str] = "GitLab has nothing at {resource}."
    FAILED_CAUSE: ClassVar[str] = "GitLab at {address} answered {operation} with status {status}."
    UNREACHABLE_CAUSE: ClassVar[str] = "Cannot reach GitLab at {address} for {operation}: {problem}."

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
            store (Optional[CredentialStore]): The credential store, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        address = (site if site else self.DEFAULT_SITE).rstrip("/")
        super().__init__(address, address + self.API_PATH, store)
        self.repository = repository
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
        return {"Accept": "application/json", self.TOKEN_HEADER: token, "User-Agent": self.USER_AGENT}

    def _detail(self, body: JsonValue, status: int) -> str:
        """Return the reason GitLab gives for a refusal.

        Args:
            body (JsonValue): The parsed body, ``None`` when it is not JSON.
            status (int): The HTTP status.

        Returns:
            str: The ``message`` or the ``error`` of the body without its full stop, the status when it has neither.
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

    def _failure(self, operation: str, method: str, url: str, status: int, body: JsonValue) -> NoReturn:
        """Raise the error of an answer that is no success.

        Args:
            operation (str): The operation the errors name.
            method (str): The HTTP method.
            url (str): The address of the request.
            status (int): The HTTP status.
            body (JsonValue): The parsed body, ``None`` when it is not JSON.

        Raises:
            SEGitHostUnauthorizedError: If the token lacks a scope, which GitLab says with a status 403.
        """
        self.logger.debug("GitLab answered %s with status %d.", operation, status)
        if status == 403 and isinstance(body, dict) and body.get("error") == "insufficient_scope":
            scope = body.get("scope")
            named = scope if isinstance(scope, str) and scope.strip() else "api"
            raise self._unsupported(
                SEGitHostUnauthorizedError,
                operation,
                f"The gitlab token lacks the {named} scope for {operation}.",
                f"Give the gitlab token the {named} scope, then run hscaffold credentials set gitlab.",
            )
        super()._failure(operation, method, url, status, body)

    ############################
    # Publicly Exposed Methods #
    ############################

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

    async def get(self, operation: str, path: str, query: Optional[Dict[str, str]] = None) -> JsonValue:
        """Read one resource.

        Args:
            operation (str): The operation that calls.
            path (str): The path below the address of the API, starting with ``/``.
            query (Optional[Dict[str, str]]): The query parameters, if any.

        Returns:
            JsonValue: The parsed answer, ``None`` when it is empty.
        """
        return await self.request(operation, "GET", path, query)

    async def post(self, operation: str, path: str, body: Dict[str, JsonValue]) -> JsonValue:
        """Create one resource.

        Args:
            operation (str): The operation that calls.
            path (str): The path below the address of the API, starting with ``/``.
            body (Dict[str, JsonValue]): The JSON body.

        Returns:
            JsonValue: The parsed answer, ``None`` when it is empty.
        """
        return await self.request(operation, "POST", path, None, body)

    async def put(self, operation: str, path: str, body: Dict[str, JsonValue]) -> JsonValue:
        """Update one resource.

        Args:
            operation (str): The operation that calls.
            path (str): The path below the address of the API, starting with ``/``.
            body (Dict[str, JsonValue]): The JSON body.

        Returns:
            JsonValue: The parsed answer, ``None`` when it is empty.
        """
        return await self.request(operation, "PUT", path, None, body)

    async def patch(self, operation: str, path: str, body: Dict[str, JsonValue]) -> JsonValue:
        """Change part of one resource.

        Args:
            operation (str): The operation that calls.
            path (str): The path below the address of the API, starting with ``/``.
            body (Dict[str, JsonValue]): The JSON body.

        Returns:
            JsonValue: The parsed answer, ``None`` when it is empty.
        """
        return await self.request(operation, "PATCH", path, None, body)

    async def delete(self, operation: str, path: str) -> None:
        """Delete one resource.

        Args:
            operation (str): The operation that calls.
            path (str): The path below the address of the API, starting with ``/``.
        """
        await self.request(operation, "DELETE", path)

    async def get_all(self, operation: str, path: str, query: Optional[Dict[str, str]] = None) -> List[JsonValue]:
        """Read a list, page after page, until ``X-Next-Page`` is absent or empty.

        Args:
            operation (str): The operation that calls.
            path (str): The path below the address of the API, starting with ``/``.
            query (Optional[Dict[str, str]]): The query parameters of every page, if any.

        Returns:
            List[JsonValue]: The items of every page, in order.
        """
        items: List[JsonValue] = []
        page = "1"
        while page:
            asked = {**(query or {}), "per_page": str(self.PAGE_SIZE_ITEMS), "page": page}
            decoded, headers = await self._call(operation, "GET", self._url(path, asked))
            if isinstance(decoded, list):
                items.extend(decoded)
            page = headers.get("x-next-page", "").strip()
        self.logger.debug("Read %d items for %s.", len(items), operation)
        return items

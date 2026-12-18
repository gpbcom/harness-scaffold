from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple
from urllib.parse import quote, urlencode

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.http.pm import ProjectToolClient
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
)


class GitLabIssueClient(ProjectToolClient):
    """Talk HTTP to the GitLab REST API v4 for the issues and boards of one project.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id the errors name.
        SERVICE (ClassVar[str]): The name of the tool, as a person reads it.
        CREDENTIAL (ClassVar[CredentialName]): The credential the token is read from.
        DEFAULT_SITE (ClassVar[str]): The site used when ``project-management.site`` is not set.
        API_PATH (ClassVar[str]): The path of the API below the site.
        TOKEN_HEADER (ClassVar[str]): The request header that carries the token.
        PAGE_SIZE_ITEMS (ClassVar[int]): The number of items asked for in each page.
        RETRY_WAIT_S (ClassVar[float]): The default wait before a request is sent again, in seconds.
        UNREACHABLE_ACTION (ClassVar[str]): What a person does about a request with no answer.
        NOT_JSON_ACTION (ClassVar[str]): What a person does about an answer that is not JSON.
        NO_PROJECT_CAUSE (ClassVar[str]): The cause of a missing project.
        NO_PROJECT_ACTION (ClassVar[str]): What a person does about a missing project.
        BAD_ID_CAUSE (ClassVar[str]): The cause of an item id that is not a number.
        BAD_ID_ACTION (ClassVar[str]): What a person does about an item id that is not a number.
        REFUSED_CAUSE (ClassVar[str]): The cause of a refused call.
        REFUSED_ACTION (ClassVar[str]): What a person does about a refused call.
        FORBIDDEN_CAUSE (ClassVar[str]): The cause of a token that GitLab refuses.
        NOT_LIST_CAUSE (ClassVar[str]): The cause of a page that is not a list.
        NOT_OBJECT_CAUSE (ClassVar[str]): The cause of a project that is not an object.
        address (str): The site, without a trailing slash.
        api_address (str): The address of the API.
        project (Optional[str]): The project path, such as ``group/name``.
        project_details (Dict[str, JsonValue]): The project itself, empty until ``details`` reads it.
        logger (Logger): Logger of the client.

    Notes:
        - **The token, the headers and the whole address of a request are never logged or put in an error.**
    """

    ADAPTER_ID: ClassVar[str] = "gitlab"
    SERVICE: ClassVar[str] = "GitLab"
    CREDENTIAL: ClassVar[CredentialName] = CredentialName.GITLAB
    DEFAULT_SITE: ClassVar[str] = "https://gitlab.com"
    API_PATH: ClassVar[str] = "/api/v4"
    TOKEN_HEADER: ClassVar[str] = "PRIVATE-TOKEN"
    PAGE_SIZE_ITEMS: ClassVar[int] = 100
    RETRY_WAIT_S: ClassVar[float] = 2.0
    UNREACHABLE_ACTION: ClassVar[str] = "Check the network and project-management.site, then try again."
    NOT_JSON_ACTION: ClassVar[str] = "Check project-management.site, then try again."
    NO_PROJECT_CAUSE: ClassVar[str] = "No project-management.project is set for {operation}."
    NO_PROJECT_ACTION: ClassVar[str] = "Set project-management.project in harness.yaml, such as group/name."
    BAD_ID_CAUSE: ClassVar[str] = "The GitLab issue id {tool_id!r} is not a number."
    BAD_ID_ACTION: ClassVar[str] = "Give the number of the issue."
    REFUSED_CAUSE: ClassVar[str] = "GitLab refused {operation}: {reason}"
    REFUSED_ACTION: ClassVar[str] = "Check project-management.project and project-management.site."
    FORBIDDEN_CAUSE: ClassVar[str] = "GitLab refused the token for {operation} with HTTP status {status}."
    NOT_LIST_CAUSE: ClassVar[str] = "GitLab answered {operation} with something that is not a list."
    NOT_OBJECT_CAUSE: ClassVar[str] = "GitLab answered {operation} with something that is not an object."

    def __init__(
        self,
        site: Optional[str] = None,
        project: Optional[str] = None,
        store: Optional[CredentialStore] = None,
        retry_wait_s: Optional[float] = None,
        timeout_s: Optional[float] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the client, which makes no call and reads no credential.

        Args:
            site (Optional[str]): The site, ``DEFAULT_SITE`` when ``None``.
            project (Optional[str]): The project path, such as ``group/name``.
            store (Optional[CredentialStore]): The credential store, a default one when ``None``.
            retry_wait_s (Optional[float]): The wait before a retry in seconds, ``RETRY_WAIT_S`` when ``None``.
            timeout_s (Optional[float]): The timeout of a request in seconds, ``TIMEOUT_S`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(
            (site if site else self.DEFAULT_SITE),
            store,
            timeout_s,
            retry_wait_s=retry_wait_s if retry_wait_s is not None else self.RETRY_WAIT_S,
        )
        self.api_address = self.address + self.API_PATH
        self.project = project
        self.project_details: Dict[str, JsonValue] = {}
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _reason(self, body: JsonValue, status: int) -> str:
        """Return the reason GitLab gives for a refusal.

        Args:
            body (JsonValue): The parsed body, ``None`` when it is not JSON.
            status (int): The HTTP status.

        Returns:
            str: The ``message`` or the ``error`` of the body, ending with a full stop, or the status.
        """
        self.logger.debug("Reading the reason of status %d.", status)
        reason = f"HTTP status {status}"
        if isinstance(body, dict):
            for key in ("message", "error"):
                found = body.get(key)
                if isinstance(found, str) and found.strip():
                    reason = found.strip()
                    break
                if isinstance(found, (list, dict)) and found:
                    reason = json.dumps(found)
                    break
        return reason if reason.endswith(".") else reason + "."

    def _call(
        self,
        operation: str,
        method: str,
        path: str,
        query: Optional[Dict[str, str]],
        body: Optional[Dict[str, JsonValue]],
    ) -> Tuple[JsonValue, Dict[str, str]]:
        """Send one request and return its answer and headers.

        Args:
            operation (str): The operation the errors name.
            method (str): The HTTP method.
            path (str): The path below the API, starting with ``/``.
            query (Optional[Dict[str, str]]): The query parameters, if any.
            body (Optional[Dict[str, JsonValue]]): The JSON body, if any.

        Returns:
            Tuple[JsonValue, Dict[str, str]]: The parsed answer, ``None`` when empty, and the headers.

        Raises:
            SEProjectToolUnauthorizedError: If the token is missing or refused.
            SEProjectToolRefusedError: If GitLab refuses the call.
        """
        headers = {
            self.TOKEN_HEADER: self._token(operation),
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        data = json.dumps(body).encode("utf-8") if body is not None else None
        url = self.api_address + path + ("?" + urlencode(query) if query else "")
        self.logger.debug("GitLab %s for %s.", method, operation)
        status, answered, raw = self._send(operation, method, url, headers, data)
        if status < 400:
            return self._decoded(operation, status, raw), answered
        if status in (401, 403):
            raise self._unsupported(
                SEProjectToolUnauthorizedError,
                operation,
                self._text(self.FORBIDDEN_CAUSE, operation, status=status),
                self._text(self.CREDENTIAL_ACTION, operation),
            )
        if status >= 500:
            raise self._unsupported(
                self.UNREACHABLE,
                operation,
                self._text(self.UNREACHABLE_CAUSE, operation, problem=f"HTTP status {status}"),
                self._text(self.UNREACHABLE_ACTION, operation),
            )
        reason = self._reason(self._loaded(raw), status)
        raise self._unsupported(
            SEProjectToolRefusedError,
            operation,
            self._text(self.REFUSED_CAUSE, operation, reason=reason),
            self._text(self.REFUSED_ACTION, operation),
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def project_path(self, operation: str, path: str = "") -> str:
        """Build the path of the project, and of a resource below it.

        Args:
            operation (str): The operation that asks.
            path (str): The path below the project, empty for the project itself.

        Returns:
            str: ``/projects/<encoded project>`` followed by the path.

        Raises:
            SEProjectToolRefusedError: If no project is set.
        """
        if not self.project:
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                self._text(self.NO_PROJECT_CAUSE, operation),
                self._text(self.NO_PROJECT_ACTION, operation),
            )
        self.logger.debug("Building the project path for %s.", operation)
        return "/projects/" + quote(self.project, safe="") + path

    def issue_path(self, operation: str, tool_id: str, path: str = "") -> str:
        """Build the path of one issue, and of a resource below it.

        Args:
            operation (str): The operation that asks.
            tool_id (str): The number of the issue.
            path (str): The path below the issue, empty for the issue itself.

        Returns:
            str: The path of the issue below the project.

        Raises:
            SEProjectToolRefusedError: If the id is not a decimal number.
        """
        if not (tool_id.isascii() and tool_id.isdigit()):
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                self._text(self.BAD_ID_CAUSE, operation, tool_id=tool_id),
                self._text(self.BAD_ID_ACTION, operation),
            )
        self.logger.debug("Building the issue path for %s.", operation)
        return self.project_path(operation, "/issues/" + tool_id + path)

    def request(
        self,
        operation: str,
        method: str,
        path: str,
        query: Optional[Dict[str, str]] = None,
        body: Optional[Dict[str, JsonValue]] = None,
    ) -> JsonValue:
        """Send one request to GitLab, sending it again when it is rate-limited.

        Args:
            operation (str): The operation of the adapter interface that the errors name.
            method (str): The HTTP method.
            path (str): The path below the API, starting with ``/``.
            query (Optional[Dict[str, str]]): The query parameters, if any.
            body (Optional[Dict[str, JsonValue]]): The JSON body, if any.

        Returns:
            JsonValue: The parsed answer, ``None`` for an empty body.
        """
        return self._call(operation, method, path, query, body)[0]

    def get_all(self, operation: str, path: str, query: Optional[Dict[str, str]] = None) -> List[Dict[str, JsonValue]]:
        """Read a list, page after page, until ``X-Next-Page`` is absent or empty.

        Args:
            operation (str): The operation that calls.
            path (str): The path below the API, starting with ``/``.
            query (Optional[Dict[str, str]]): The query parameters of every page, if any.

        Returns:
            List[Dict[str, JsonValue]]: The objects of every page, in order.

        Raises:
            SEProjectToolRefusedError: If a page is not a list.
        """
        items: List[Dict[str, JsonValue]] = []
        page = "1"
        while page:
            asked = {**(query or {}), "per_page": str(self.PAGE_SIZE_ITEMS), "page": page}
            decoded, headers = self._call(operation, "GET", path, asked, None)
            if not isinstance(decoded, list):
                raise self._unsupported(
                    SEProjectToolRefusedError,
                    operation,
                    self._text(self.NOT_LIST_CAUSE, operation),
                    self._text(self.NOT_JSON_ACTION, operation),
                )
            items.extend(item for item in decoded if isinstance(item, dict))
            page = headers.get("x-next-page", "").strip()
        self.logger.debug("Read %d items for %s.", len(items), operation)
        return items

    def details(self, operation: str) -> Dict[str, JsonValue]:
        """Read the project itself once and keep it.

        Args:
            operation (str): The operation that asks.

        Returns:
            Dict[str, JsonValue]: The project as GitLab describes it.

        Raises:
            SEProjectToolRefusedError: If the answer is not an object.
        """
        if self.project_details:
            return self.project_details
        decoded = self.request(operation, "GET", self.project_path(operation))
        if not isinstance(decoded, dict):
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                self._text(self.NOT_OBJECT_CAUSE, operation),
                self._text(self.NOT_JSON_ACTION, operation),
            )
        self.project_details = decoded
        self.logger.debug("Read the project for %s.", operation)
        return self.project_details

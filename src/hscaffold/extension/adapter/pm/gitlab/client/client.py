from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple, Type, TypeVar
from urllib.parse import quote, urlencode

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.extension.adapter.http.pm import ProjectToolClient
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
)
from hscaffold.model.extension.adapter.pm.gitlab.project.exception import SEInvalidGitLabProjectException
from hscaffold.model.extension.adapter.pm.gitlab.project.project import GitLabProject
from hscaffold.model.extension.adapter.pm.model import PmModel

AnswerT = TypeVar("AnswerT", bound=PmModel)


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
        NOT_OBJECT_CAUSE (ClassVar[str]): The cause of an answer that is not an object.
        BAD_ANSWER_CAUSE (ClassVar[str]): The cause of an answer that the model of its resource refuses.
        address (str): The site, without a trailing slash.
        api_address (str): The address of the API.
        project (Optional[str]): The project path, such as ``group/name``.
        project_details (Optional[GitLabProject]): The project itself, ``None`` until ``details`` reads it.
        logger (Logger): Logger of the client.

    Notes:
        - **The token, the headers and the whole address of a request are never logged or put in an error.**
        - Each answer read is built as the model of its resource kind, which ignores the keys it does not declare.
        - **The value of an answer a model refuses is never logged**: only the type of the error is.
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
    BAD_ANSWER_CAUSE: ClassVar[str] = "GitLab answered {operation} with an answer of an unexpected shape."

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
        self.project_details: Optional[GitLabProject] = None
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

    def _built(self, operation: str, answer: Type[AnswerT], value: JsonValue) -> AnswerT:
        """Build the model of one answer of GitLab.

        Args:
            operation (str): The operation the errors name.
            answer (Type[AnswerT]): The model of the resource.
            value (JsonValue): The decoded answer.

        Returns:
            AnswerT: The model, without the keys it does not declare.

        Raises:
            SEProjectToolRefusedError: If the value is not an object, or the model refuses it.
        """
        if not isinstance(value, dict):
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                self._text(self.NOT_OBJECT_CAUSE, operation),
                self._text(self.NOT_JSON_ACTION, operation),
            )
        try:
            built = answer.model_validate(value, extra="ignore")
        except (ValidationError, SEInvalidModelException) as error:
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                self._text(self.BAD_ANSWER_CAUSE, operation),
                self._text(self.NOT_JSON_ACTION, operation),
            ) from error
        self.logger.debug("Built the answer of %s.", operation)
        return built

    def _entry(self, operation: str, item: Type[AnswerT], value: JsonValue) -> Optional[AnswerT]:
        """Build the model of one entry of a list, skipping an entry of an unexpected shape.

        Args:
            operation (str): The operation that calls.
            item (Type[AnswerT]): The model of an entry.
            value (JsonValue): The decoded entry.

        Returns:
            Optional[AnswerT]: The model, ``None`` when the entry is not an object or the model refuses it.
        """
        if not isinstance(value, dict):
            self.logger.warning("Skipped an entry of %s: %s.", operation, "not an object")
            return None
        try:
            built = item.model_validate(value, extra="ignore")
        except (ValidationError, SEInvalidModelException) as error:
            self.logger.warning("Skipped an entry of %s: %s.", operation, type(error).__name__)
            return None
        self.logger.debug("Built an entry of %s.", operation)
        return built

    async def _call(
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
        status, answered, raw = await self._send_async(operation, method, url, headers, data)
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

    async def request(
        self,
        operation: str,
        method: str,
        path: str,
        answer: Type[AnswerT],
        query: Optional[Dict[str, str]] = None,
        body: Optional[Dict[str, JsonValue]] = None,
    ) -> AnswerT:
        """Send one request to GitLab, sending it again when it is rate-limited, and read its answer.

        Args:
            operation (str): The operation of the adapter interface that the errors name.
            method (str): The HTTP method.
            path (str): The path below the API, starting with ``/``.
            answer (Type[AnswerT]): The model of the resource GitLab answers.
            query (Optional[Dict[str, str]]): The query parameters, if any.
            body (Optional[Dict[str, JsonValue]]): The JSON body, if any.

        Returns:
            AnswerT: The answer, as its model.

        Raises:
            SEProjectToolRefusedError: If GitLab refuses the call, or the answer is not one the model accepts.
        """
        value = (await self._call(operation, method, path, query, body))[0]
        self.logger.debug("Reading the answer of %s.", operation)
        return self._built(operation, answer, value)

    async def send(self, operation: str, method: str, path: str, body: Optional[Dict[str, JsonValue]] = None) -> None:
        """Send one request whose answer is not read.

        Args:
            operation (str): The operation the errors name.
            method (str): The HTTP method.
            path (str): The path below the API, starting with ``/``.
            body (Optional[Dict[str, JsonValue]]): The JSON body, if any.
        """
        await self._call(operation, method, path, None, body)
        self.logger.debug("Sent a %s for %s.", method, operation)

    async def get_all(
        self, operation: str, path: str, item: Type[AnswerT], query: Optional[Dict[str, str]] = None
    ) -> List[AnswerT]:
        """Read a list, page after page, until ``X-Next-Page`` is absent or empty.

        Args:
            operation (str): The operation that calls.
            path (str): The path below the API, starting with ``/``.
            item (Type[AnswerT]): The model of an entry.
            query (Optional[Dict[str, str]]): The query parameters of every page, if any.

        Returns:
            List[AnswerT]: The entries of every page, in order, without those of an unexpected shape.

        Raises:
            SEProjectToolRefusedError: If a page is not a list.
        """
        items: List[AnswerT] = []
        page = "1"
        while page:
            asked = {**(query or {}), "per_page": str(self.PAGE_SIZE_ITEMS), "page": page}
            decoded, headers = await self._call(operation, "GET", path, asked, None)
            if not isinstance(decoded, list):
                raise self._unsupported(
                    SEProjectToolRefusedError,
                    operation,
                    self._text(self.NOT_LIST_CAUSE, operation),
                    self._text(self.NOT_JSON_ACTION, operation),
                )
            built = (self._entry(operation, item, value) for value in decoded)
            items.extend(entry for entry in built if entry is not None)
            page = headers.get("x-next-page", "").strip()
        self.logger.debug("Read %d items for %s.", len(items), operation)
        return items

    async def details(self, operation: str) -> GitLabProject:
        """Read the project itself once and keep it.

        Args:
            operation (str): The operation that asks.

        Returns:
            GitLabProject: The project as GitLab describes it.

        Raises:
            SEProjectToolRefusedError: If the answer is not an object that describes a project.
        """
        if self.project_details is not None:
            return self.project_details
        decoded = (await self._call(operation, "GET", self.project_path(operation), None, None))[0]
        if not isinstance(decoded, dict):
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                self._text(self.NOT_OBJECT_CAUSE, operation),
                self._text(self.NOT_JSON_ACTION, operation),
            )
        found = decoded.get("namespace")
        namespace = found if isinstance(found, dict) else {}
        try:
            self.project_details = GitLabProject.model_validate(
                {
                    "id": decoded.get("id"),
                    "path_with_namespace": decoded.get("path_with_namespace"),
                    "web_url": decoded.get("web_url"),
                    "namespace_kind": namespace.get("kind"),
                    "namespace_path": namespace.get("full_path"),
                }
            )
        except SEInvalidGitLabProjectException as error:
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                self._text(self.NOT_OBJECT_CAUSE, operation),
                self._text(self.NOT_JSON_ACTION, operation),
            ) from error
        self.logger.debug("Read the project for %s.", operation)
        return self.project_details

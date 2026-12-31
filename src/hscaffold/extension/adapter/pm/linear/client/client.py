from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional, Tuple, Type, TypeVar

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
from hscaffold.model.extension.adapter.pm.linear.answer.answer import LinearAnswer

AnswerT = TypeVar("AnswerT", bound=LinearAnswer)


class LinearGraphqlClient(ProjectToolClient):
    """Send GraphQL documents to Linear with the standard library, using the token of the credential store.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter, as the errors name it.
        SERVICE (ClassVar[str]): The name of the tool, as a person reads it.
        CREDENTIAL (ClassVar[CredentialName]): The credential the token is read from.
        ENDPOINT (ClassVar[str]): The GraphQL endpoint of Linear.
        API_KEY_PREFIX (ClassVar[str]): The start of a personal API key, sent as the header itself.
        RETRY_WAIT_S (ClassVar[float]): The default wait before a retry, in seconds.
        AUTH_CODES (ClassVar[Tuple[str, ...]]): The error codes of a refused credential.
        RATE_CODE (ClassVar[str]): The error code of a rate limit.
        ISSUE_FIELDS_HEAD (ClassVar[str]): The scalar and single-object fields selected for every issue.
        ISSUE_FIELDS (ClassVar[str]): The fields of one issue read alone, with wide nested connections.
        ISSUE_LIST_FIELDS (ClassVar[str]): The fields of an issue in a page, with small nested connections.
        TEAM_LABELS (ClassVar[str]): Reads one page of the labels of a team.
        VIEWER (ClassVar[str]): Reads the account of the token.
        TEAM (ClassVar[str]): Reads a team by key, with its states and labels, and the organisation's URL key.
        ISSUES (ClassVar[str]): Reads one page of at most 50 issues of a team.
        ISSUE (ClassVar[str]): Reads one issue by id.
        ISSUE_CREATE (ClassVar[str]): Creates one issue.
        ISSUE_UPDATE (ClassVar[str]): Updates one issue.
        ISSUE_RELATION_CREATE (ClassVar[str]): Creates one relation between two issues.
        USERS (ClassVar[str]): Reads the users of the workspace.
        ISSUE_LABEL_CREATE (ClassVar[str]): Creates one label of a team.
        PROJECTS (ClassVar[str]): Reads the projects of the workspace.
        PROJECT_CREATE (ClassVar[str]): Creates one project.
        PROJECT_UPDATE (ClassVar[str]): Updates one project.
        logger (Logger): Logger of the class.

    Notes:
        - **The token is sent only in the ``Authorization`` header, and is never logged or quoted in an error.**
        - It holds every GraphQL document the adapter sends, one per operation of the wire protocol.
    """

    ADAPTER_ID: ClassVar[str] = "linear"
    SERVICE: ClassVar[str] = "Linear"
    CREDENTIAL: ClassVar[CredentialName] = CredentialName.LINEAR
    ENDPOINT: ClassVar[str] = "https://api.linear.app/graphql"
    API_KEY_PREFIX: ClassVar[str] = "lin_api_"
    RETRY_WAIT_S: ClassVar[float] = 2.0
    AUTH_CODES: ClassVar[Tuple[str, ...]] = ("AUTHENTICATION_ERROR", "FORBIDDEN")
    RATE_CODE: ClassVar[str] = "RATELIMITED"
    ISSUE_FIELDS_HEAD: ClassVar[str] = (
        "id identifier title description url priority "
        "state { id name type } assignee { id name displayName email } "
        "project { id name state } parent { id title } "
    )
    ISSUE_FIELDS: ClassVar[str] = (
        ISSUE_FIELDS_HEAD
        + "labels(first: 250) { nodes { id name } } "
        + "inverseRelations(first: 100) { nodes { type issue { id title } } }"
    )
    ISSUE_LIST_FIELDS: ClassVar[str] = (
        ISSUE_FIELDS_HEAD
        + "labels(first: 20) { nodes { id name } } "
        + "inverseRelations(first: 30) { nodes { type issue { id title } } }"
    )
    VIEWER: ClassVar[str] = "query Viewer { viewer { id name displayName email } }"
    TEAM: ClassVar[str] = (
        "query Team($key: String!) { organization { urlKey } "
        "teams(first: 1, filter: { key: { eq: $key } }) { nodes { id key name "
        "states(first: 100) { nodes { id name type } } "
        "labels(first: 100) { nodes { id name } pageInfo { hasNextPage endCursor } } } } }"
    )
    TEAM_LABELS: ClassVar[str] = (
        "query TeamLabels($id: String!, $after: String) { team(id: $id) { "
        "labels(first: 100, after: $after) { nodes { id name } pageInfo { hasNextPage endCursor } } } }"
    )
    ISSUES: ClassVar[str] = (
        "query Issues($teamId: ID!, $after: String) { "
        "issues(filter: { team: { id: { eq: $teamId } } }, first: 50, after: $after) { "
        "nodes { " + ISSUE_LIST_FIELDS + " } pageInfo { hasNextPage endCursor } } }"
    )
    ISSUE: ClassVar[str] = "query Issue($id: String!) { issue(id: $id) { " + ISSUE_FIELDS + " } }"
    ISSUE_CREATE: ClassVar[str] = (
        "mutation IssueCreate($input: IssueCreateInput!) { "
        "issueCreate(input: $input) { success issue { " + ISSUE_FIELDS + " } } }"
    )
    ISSUE_UPDATE: ClassVar[str] = (
        "mutation IssueUpdate($id: String!, $input: IssueUpdateInput!) { "
        "issueUpdate(id: $id, input: $input) { success issue { " + ISSUE_FIELDS + " } } }"
    )
    ISSUE_RELATION_CREATE: ClassVar[str] = (
        "mutation IssueRelationCreate($input: IssueRelationCreateInput!) { "
        "issueRelationCreate(input: $input) { success issueRelation { id type } } }"
    )
    USERS: ClassVar[str] = (
        "query Users($after: String) { users(first: 100, after: $after) { "
        "nodes { id name displayName email active } pageInfo { hasNextPage endCursor } } }"
    )
    ISSUE_LABEL_CREATE: ClassVar[str] = (
        "mutation IssueLabelCreate($input: IssueLabelCreateInput!) { "
        "issueLabelCreate(input: $input) { success issueLabel { id name } } }"
    )
    PROJECTS: ClassVar[str] = (
        "query Projects($after: String) { projects(first: 100, after: $after) { "
        "nodes { id name state } pageInfo { hasNextPage endCursor } } }"
    )
    PROJECT_CREATE: ClassVar[str] = (
        "mutation ProjectCreate($input: ProjectCreateInput!) { "
        "projectCreate(input: $input) { success project { id name state } } }"
    )
    PROJECT_UPDATE: ClassVar[str] = (
        "mutation ProjectUpdate($id: String!, $input: ProjectUpdateInput!) { "
        "projectUpdate(id: $id, input: $input) { success project { id name state } } }"
    )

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
        super().__init__(
            endpoint if endpoint is not None else self.ENDPOINT, store, timeout_s, retry_wait_s=retry_wait_s
        )
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _first_error(self, body: JsonValue) -> Tuple[str, str]:
        """Read the message and the code of the first GraphQL error.

        Args:
            body (Dict[str, JsonValue]): The decoded answer.

        Returns:
            Tuple[str, str]: The message and the code, each empty when absent.
        """
        self.logger.debug("Reading the first GraphQL error.")
        errors = body.get("errors") if isinstance(body, dict) else None
        if not isinstance(errors, list) or not errors or not isinstance(errors[0], dict):
            return "", ""
        first = errors[0]
        message = first.get("message")
        extensions = first.get("extensions")
        code = extensions.get("code") if isinstance(extensions, dict) else None
        return (message if isinstance(message, str) else ""), (code if isinstance(code, str) else "")

    def _wait_s(self, status: int, headers: Dict[str, str], raw: bytes, retries: int) -> Optional[float]:
        """Return the same wait before each retry of a call Linear rate-limits, by its status or by its error code.

        Args:
            status (int): The HTTP status.
            headers (Dict[str, str]): The headers of the answer, with lower-case names.
            raw (bytes): The body of the answer.
            retries (int): The number of retries already made.

        Returns:
            Optional[float]: The wait in seconds after a rate limit, ``None`` for any other answer.
        """
        self.logger.debug("Looking for a rate limit in the answer of status %d.", status)
        limited = status == 429 or self._first_error(self._loaded(raw))[1] == self.RATE_CODE
        return self.retry_wait_s if limited else None

    def _answer(
        self, operation: str, operation_name: str, body: Dict[str, JsonValue], answer: Type[AnswerT]
    ) -> AnswerT:
        """Read the ``data`` object of a GraphQL answer as its answer model.

        Args:
            operation (str): The operation of the adapter interface that calls, as errors name it.
            operation_name (str): The GraphQL operation name sent.
            body (Dict[str, JsonValue]): The decoded answer.
            answer (Type[AnswerT]): The answer model of the document.

        Returns:
            AnswerT: The ``data`` object of the answer, read as ``answer``.

        Raises:
            SEProjectToolRefusedError: If there is no ``data`` object, or its model refuses it.
        """
        self.logger.debug("Reading the data of the Linear operation %s.", operation_name)
        data = body.get("data")
        if not isinstance(data, dict):
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                f"Linear answered {operation_name} with no data",
                "Check the call, the token permissions and the workspace.",
            )
        try:
            return answer.model_validate(data)
        except (ValidationError, SEInvalidModelException) as error:
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                f"Linear answered {operation_name} with a shape its model refuses: {type(error).__name__}",
                "Check that the document and its answer model select the same fields.",
            ) from error

    ############################
    # Publicly Exposed Methods #
    ############################

    async def execute(
        self,
        operation: str,
        operation_name: str,
        query: str,
        variables: Dict[str, JsonValue],
        answer: Type[AnswerT],
    ) -> AnswerT:
        """Send one GraphQL document, retrying after a rate limit at most ``RETRIES_MAX`` times.

        Args:
            operation (str): The operation of the adapter interface that calls, as errors name it.
            operation_name (str): The GraphQL operation name sent.
            query (str): The GraphQL document.
            variables (Dict[str, JsonValue]): The variables of the document.
            answer (Type[AnswerT]): The answer model of the document, one per document.

        Returns:
            AnswerT: The ``data`` object of the answer, read as ``answer``.

        Raises:
            SEProjectToolUnauthorizedError: If the token is missing or refused.
            SEProjectToolRefusedError: If Linear answers with any other error, with no ``data`` object, or with a
                ``data`` object its model refuses.
        """
        token = self._token(operation)
        headers = {
            "Content-Type": "application/json",
            "Authorization": token if token.startswith(self.API_KEY_PREFIX) else f"Bearer {token}",
        }
        payload = json.dumps({"operationName": operation_name, "query": query, "variables": variables}).encode("utf-8")
        self.logger.debug("Sending the Linear operation %s for %s.", operation_name, operation)
        status, _, raw = await self._send_async(operation, "POST", self.address, headers, payload)
        loaded = self._loaded(raw)
        body = loaded if isinstance(loaded, dict) else {}
        message, code = self._first_error(body)
        if status in (401, 403) or code in self.AUTH_CODES:
            raise self._unsupported(
                SEProjectToolUnauthorizedError,
                operation,
                f"Linear refused the linear token with status {status}.",
                self._text(self.CREDENTIAL_ACTION, operation),
            )
        if status >= 400 or "errors" in body:
            reason = (message or f"status {status}").replace(token, "***").rstrip(".")
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                f"Linear refused {operation}: {reason}.",
                "Check the call, the token permissions and the workspace.",
            )
        return self._answer(operation, operation_name, body, answer)

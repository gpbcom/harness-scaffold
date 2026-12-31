from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple, Type, TypeVar

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.extension.adapter.http.pm import ProjectToolClient
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.model import PmModel

AnswerT = TypeVar("AnswerT", bound=GitHubAnswer)
ResourceT = TypeVar("ResourceT", bound=PmModel)


class GitHubApiClient(ProjectToolClient):
    """Send the GraphQL and REST requests of the GitHub Projects adapter, and map their failures to its errors.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter that errors name.
        SERVICE (ClassVar[str]): The name of the tool, as a person reads it.
        CREDENTIAL (ClassVar[CredentialName]): The credential that holds the token.
        RETRY_WAIT_S (ClassVar[float]): The wait before a retry when GitHub names none, in seconds.
        USER_AGENT (ClassVar[str]): The ``User-Agent`` header.
        CREDENTIAL_CAUSE (ClassVar[str]): The cause of a missing token.
        CREDENTIAL_ACTION (ClassVar[str]): The sentence that says how to store the token.
        UNREACHABLE_CAUSE (ClassVar[str]): The cause of a request with no answer.
        UNREACHABLE_ACTION (ClassVar[str]): What a person does about a request with no answer.
        RATE_CAUSE (ClassVar[str]): The cause of a rate limit that outlasts the retries.
        RATE_ACTION (ClassVar[str]): What a person does about a rate limit.
        QUERY_OPERATION (ClassVar[str]): The operation that the error of a missing document names.
        QUERY_SUFFIX (ClassVar[str]): The suffix of the file of a GraphQL document.
        BAD_ANSWER_CAUSE (ClassVar[str]): The cause of an answer whose data the answer model refuses.
        BAD_ANSWER_ACTION (ClassVar[str]): What a person does about an answer of an unexpected shape.
        NOT_OBJECT_CAUSE (ClassVar[str]): The cause of a REST answer that is no JSON object.
        NOT_LIST_CAUSE (ClassVar[str]): The cause of a REST answer that is no JSON array of objects.
        graphql_url (str): The address of the GraphQL endpoint.
        folder (Path): The folder of the GraphQL documents, one file per operation.
        granted_scopes (Optional[List[str]]): The scopes of the token, from the last answer, None when it names none.
        logger (Logger): The logger of the class.
    """

    ADAPTER_ID: ClassVar[str] = "github-projects"
    SERVICE: ClassVar[str] = "GitHub"
    CREDENTIAL: ClassVar[CredentialName] = CredentialName.GITHUB
    RETRY_WAIT_S: ClassVar[float] = 0.0
    USER_AGENT: ClassVar[str] = "hscaffold"
    CREDENTIAL_CAUSE: ClassVar[str] = "No token is available for the {credential} credential ({problem})."
    CREDENTIAL_ACTION: ClassVar[str] = "Set the variable {variable}, or run hscaffold credentials set {credential}."
    UNREACHABLE_CAUSE: ClassVar[str] = "GitHub did not answer ({problem})."
    UNREACHABLE_ACTION: ClassVar[str] = "Check the network and the site, then try again."
    RATE_CAUSE: ClassVar[str] = "GitHub still rate-limits the calls after several retries."
    RATE_ACTION: ClassVar[str] = "Wait a while, then try again."
    QUERY_OPERATION: ClassVar[str] = "query"
    QUERY_SUFFIX: ClassVar[str] = ".graphql"
    BAD_ANSWER_CAUSE: ClassVar[str] = "GitHub answered {name} with data of an unexpected shape ({kind})."
    BAD_ANSWER_ACTION: ClassVar[str] = "Try again later, and report it if it lasts."
    NOT_OBJECT_CAUSE: ClassVar[str] = "GitHub answered {method} {path} with no JSON object."
    NOT_LIST_CAUSE: ClassVar[str] = "GitHub answered GET {path} with no JSON array of objects."

    def __init__(
        self,
        graphql_url: str,
        rest_url: str,
        store: Optional[CredentialStore] = None,
        folder: Optional[Path] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the client, which sends nothing and reads no token.

        Args:
            graphql_url (str): The address of the GraphQL endpoint.
            rest_url (str): The address that REST paths are added to.
            store (Optional[CredentialStore]): The credential store, a new one by default.
            folder (Optional[Path]): The folder of the GraphQL documents, the packaged one by default.
            logger (Optional[Logger]): The logger of the class.
        """
        super().__init__(rest_url, store)
        self.graphql_url = graphql_url
        self.folder = folder if folder is not None else Path(__file__).resolve().parent / "query"
        self.granted_scopes: Optional[List[str]] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _sentence(self, message: str) -> str:
        """End a message from GitHub with a full stop.

        Args:
            message (str): The message.

        Returns:
            str: The message, stripped, ending with a full stop.
        """
        return message.strip().rstrip(".") + "."

    def _message_of(self, payload: JsonValue, fallback: str) -> str:
        """Read GitHub's ``message`` from an answer.

        Args:
            payload (JsonValue): The parsed answer.
            fallback (str): The text to use when the answer holds no message.

        Returns:
            str: The message, or the fallback.
        """
        if isinstance(payload, dict):
            message = payload.get("message")
            if isinstance(message, str) and message.strip():
                return message
        self.logger.debug("The answer holds no message.")
        return fallback

    def _first_error(self, payload: JsonValue) -> Optional[Dict[str, JsonValue]]:
        """Find the first GraphQL error of an answer.

        Args:
            payload (JsonValue): The parsed answer.

        Returns:
            Optional[Dict[str, JsonValue]]: The first error, None when there is none.
        """
        if isinstance(payload, dict):
            errors = payload.get("errors")
            if isinstance(errors, list) and errors and isinstance(errors[0], dict):
                self.logger.debug("The answer holds %d GraphQL errors.", len(errors))
                return errors[0]
        return None

    def _wait_s(self, status: int, headers: Dict[str, str], raw: bytes, retries: int) -> Optional[float]:
        """Tell whether an answer is a rate limit, and how long to wait.

        Args:
            status (int): The HTTP status.
            headers (Dict[str, str]): The headers, with lower-case names.
            raw (bytes): The body of the answer.
            retries (int): The number of retries already made.

        Returns:
            Optional[float]: The seconds to wait, None when the answer is no rate limit.
        """
        asked = "retry-after" in headers or headers.get("x-ratelimit-remaining") == "0"
        first = self._first_error(self._loaded(raw))
        if (status in (403, 429) and asked) or (first is not None and first.get("type") == "RATE_LIMITED"):
            self.logger.debug("The answer of status %d is a rate limit.", status)
            return self._asked_wait_s(headers, self.retry_wait_s)
        return None

    def _status_failure(self, status: int, payload: JsonValue) -> Optional[Tuple[Type[SEProjectToolError], str, str]]:
        """Classify the HTTP status of an answer.

        Args:
            status (int): The HTTP status.
            payload (JsonValue): The parsed answer.

        Returns:
            Optional[Tuple[Type[SEProjectToolError], str, str]]: The error class, cause and action, None for a success.
        """
        if 200 <= status < 300:
            return None
        message = self._sentence(self._message_of(payload, f"HTTP status {status}"))
        self.logger.debug("The answer has the HTTP status %d.", status)
        if status in (401, 403):
            return (
                SEProjectToolUnauthorizedError,
                f"GitHub refused the token: {message}",
                "Give the github credential the scopes the adapter needs.",
            )
        if status >= 500:
            return (SEProjectToolUnreachableError, f"GitHub failed with HTTP status {status}.", "Try again later.")
        return (
            SEProjectToolRefusedError,
            f"GitHub refused the call: {message}",
            "Check the request and the project settings.",
        )

    def _graphql_failure(self, payload: JsonValue) -> Optional[Tuple[Type[SEProjectToolError], str, str]]:
        """Classify the ``errors`` list of a GraphQL answer.

        Args:
            payload (JsonValue): The parsed answer.

        Returns:
            Optional[Tuple[Type[SEProjectToolError], str, str]]: The error class, cause and action, None without error.
        """
        first = self._first_error(payload)
        if first is None:
            return None
        message = self._sentence(str(first.get("message") or "GitHub returned an error"))
        kind = first.get("type")
        self.logger.debug("The first GraphQL error has the type %s.", kind)
        if kind == "INSUFFICIENT_SCOPES":
            return (
                SEProjectToolUnauthorizedError,
                f"The github credential lacks a scope: {message}",
                "Give the github token that scope, then try again.",
            )
        if kind == "NOT_FOUND":
            return (SEProjectToolRefusedError, f"GitHub found nothing: {message}", "Check the id or the name.")
        return (
            SEProjectToolRefusedError,
            f"GitHub refused the call: {message}",
            "Check the request and the project settings.",
        )

    def _file_name(self, name: str) -> str:
        """Turn an operation name into its file name.

        Args:
            name (str): The operation name in PascalCase.

        Returns:
            str: The file name in kebab-case, such as ``create-project.graphql``.
        """
        return re.sub(r"(?<!^)(?=[A-Z])", "-", name).lower() + self.QUERY_SUFFIX

    def _operation_name(self, path: Path) -> str:
        """Turn a document file into its operation name.

        Args:
            path (Path): The document file.

        Returns:
            str: The operation name in PascalCase.
        """
        return "".join(part.capitalize() for part in path.name[: -len(self.QUERY_SUFFIX)].split("-"))

    def _built(self, operation: str, name: str, answer: Type[ResourceT], value: JsonValue) -> ResourceT:
        """Build the resource of one REST answer object, ignoring the keys its model does not read.

        Args:
            operation (str): The adapter operation.
            name (str): The method and path of the request, as errors name them.
            answer (Type[ResourceT]): The model of the resource.
            value (JsonValue): The answer object.

        Returns:
            ResourceT: The resource.

        Raises:
            SEProjectToolRefusedError: When the model refuses the object.
        """
        try:
            built = answer.model_validate(value, extra="ignore")
        except (ValidationError, SEInvalidModelException) as error:
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                self.BAD_ANSWER_CAUSE.format(name=name, kind=type(error).__name__),
                self.BAD_ANSWER_ACTION,
            ) from error
        self.logger.debug("Read a %s of %s.", answer.__name__, name)
        return built

    async def _call(self, operation: str, method: str, url: str, body: Optional[Dict[str, JsonValue]]) -> JsonValue:
        """Send one request, and note the scopes of the token.

        Args:
            operation (str): The adapter operation.
            method (str): The HTTP method.
            url (str): The address.
            body (Optional[Dict[str, JsonValue]]): The JSON body, None for none.

        Returns:
            JsonValue: The parsed answer, None when it is empty or is not JSON.

        Raises:
            SEProjectToolError: When the status is not one of a success.
        """
        headers = {
            "Authorization": f"bearer {self._token(operation)}",
            "Content-Type": "application/json",
            "Accept": "application/vnd.github+json",
            "User-Agent": self.USER_AGENT,
        }
        data = json.dumps(body).encode("utf-8") if body is not None else None
        self.logger.debug("Sending %s for %s.", method, operation)
        status, answered, raw = await self._send_async(operation, method, url, headers, data)
        scopes = answered.get("x-oauth-scopes")
        self.granted_scopes = (
            [item.strip() for item in scopes.split(",") if item.strip()] if scopes is not None else None
        )
        payload = self._loaded(raw)
        failure = self._status_failure(status, payload)
        if failure is not None:
            raise self._unsupported(failure[0], operation, failure[1], failure[2])
        return payload

    ############################
    # Publicly Exposed Methods #
    ############################

    def document(self, name: str) -> str:
        """Read the document of one operation.

        Args:
            name (str): The operation name in PascalCase, such as ``CreateProject``.

        Returns:
            str: The text of the document.

        Raises:
            SEProjectToolRefusedError: When there is no document of that name.
        """
        path = self.folder / self._file_name(name)
        if not name.isalnum() or not path.is_file():
            raise self._unsupported(
                SEProjectToolRefusedError,
                self.QUERY_OPERATION,
                f"The library has no GraphQL document named {name!r}.",
                "Use one of the operation names of the library.",
            )
        self.logger.debug("Read the GraphQL document %s.", name)
        return path.read_text(encoding="utf-8")

    def names(self) -> List[str]:
        """List the operations of the documents.

        Returns:
            List[str]: The operation names in PascalCase, sorted.
        """
        names = sorted(self._operation_name(path) for path in self.folder.glob(f"*{self.QUERY_SUFFIX}"))
        self.logger.debug("Found %d GraphQL documents.", len(names))
        return names

    async def graphql(self, operation: str, answer: Type[AnswerT], variables: Dict[str, JsonValue]) -> AnswerT:
        """Run the GraphQL document of an answer model.

        Args:
            operation (str): The adapter operation that errors and logs name, such as ``move_item``.
            answer (Type[AnswerT]): The model of the answer, whose ``DOCUMENT`` names the document.
            variables (Dict[str, JsonValue]): The variables of the document.

        Returns:
            AnswerT: The ``data`` object of the answer.

        Raises:
            SEProjectToolError: When the answer holds an error, no data, or data the model refuses.
        """
        name = answer.DOCUMENT
        body: Dict[str, JsonValue] = {
            "query": self.document(name),
            "variables": variables,
            "operationName": name,
        }
        payload = await self._call(operation, "POST", self.graphql_url, body)
        failure = self._graphql_failure(payload)
        data = payload.get("data") if isinstance(payload, dict) else None
        if failure is None and not isinstance(data, dict):
            failure = (SEProjectToolRefusedError, f"GitHub answered {name} with no data.", "Try again later.")
        if failure is not None:
            raise self._unsupported(failure[0], operation, failure[1], failure[2])
        try:
            built = answer.model_validate(data)
        except (ValidationError, SEInvalidModelException) as error:
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                self.BAD_ANSWER_CAUSE.format(name=name, kind=type(error).__name__),
                self.BAD_ANSWER_ACTION,
            ) from error
        self.logger.debug("GitHub answered %s.", name)
        return built

    async def rest(
        self,
        operation: str,
        method: str,
        path: str,
        answer: Type[ResourceT],
        body: Optional[Dict[str, JsonValue]] = None,
    ) -> ResourceT:
        """Call one REST endpoint that answers one resource.

        Args:
            operation (str): The adapter operation that errors and logs name.
            method (str): The HTTP method.
            path (str): The path, starting with ``/repos/``.
            answer (Type[ResourceT]): The model of the resource.
            body (Optional[Dict[str, JsonValue]]): The JSON body, None for none.

        Returns:
            ResourceT: The resource.

        Raises:
            SEProjectToolRefusedError: When the answer is no JSON object, or the model refuses it.
        """
        payload = await self._call(operation, method, self.address + path, body)
        self.logger.debug("GitHub answered %s %s.", method, path)
        if not isinstance(payload, dict):
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                self.NOT_OBJECT_CAUSE.format(method=method, path=path),
                self.BAD_ANSWER_ACTION,
            )
        return self._built(operation, f"{method} {path}", answer, payload)

    async def rest_list(self, operation: str, path: str, answer: Type[ResourceT]) -> List[ResourceT]:
        """Read the resources that one ``GET`` lists.

        Args:
            operation (str): The adapter operation that errors and logs name.
            path (str): The path, starting with ``/repos/``.
            answer (Type[ResourceT]): The model of each resource.

        Returns:
            List[ResourceT]: The resources, in the order of the answer.

        Raises:
            SEProjectToolRefusedError: When the answer is no JSON array of objects, or the model refuses an entry.
        """
        payload = await self._call(operation, "GET", self.address + path, None)
        if not isinstance(payload, list) or not all(isinstance(entry, dict) for entry in payload):
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                self.NOT_LIST_CAUSE.format(path=path),
                self.BAD_ANSWER_ACTION,
            )
        found = [self._built(operation, f"GET {path}", answer, entry) for entry in payload]
        self.logger.debug("GitHub listed %d entries for GET %s.", len(found), path)
        return found

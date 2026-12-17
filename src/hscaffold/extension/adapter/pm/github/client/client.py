from __future__ import annotations

# Standard library imports
import json
import time
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple, Type
from urllib.error import HTTPError
from urllib.request import Request, urlopen

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.exception import SECredentialKeyringError, SECredentialMissingError
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.github.client.query.library import QueryLibrary
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)


class GitHubApiClient:
    """Send the GraphQL and REST requests of the GitHub Projects adapter, and map their failures to its errors.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter that errors name.
        CREDENTIAL (ClassVar[CredentialName]): The credential that holds the token.
        RETRIES_MAX (ClassVar[int]): The most times a rate-limited request is sent again.
        WAIT_S_MAX (ClassVar[float]): The longest wait before a retry, in seconds.
        TIMEOUT_S (ClassVar[float]): The timeout of one request, in seconds.
        USER_AGENT (ClassVar[str]): The ``User-Agent`` header.
        graphql_url (str): The address of the GraphQL endpoint.
        rest_url (str): The address that REST paths are added to.
        store (CredentialStore): The store the token is read from.
        library (QueryLibrary): The GraphQL documents.
        granted_scopes (Optional[List[str]]): The scopes of the token, from the last answer, None when it names none.
        requests_sent (int): The HTTP requests sent, retries included.
        bearer (Optional[str]): The ``Authorization`` header, held once the token is read.
        logger (Logger): The logger of the class.
    """

    ADAPTER_ID: ClassVar[str] = "github-projects"
    CREDENTIAL: ClassVar[CredentialName] = CredentialName.GITHUB
    RETRIES_MAX: ClassVar[int] = 3
    WAIT_S_MAX: ClassVar[float] = 60.0
    TIMEOUT_S: ClassVar[float] = 30.0
    USER_AGENT: ClassVar[str] = "hscaffold"

    def __init__(
        self,
        graphql_url: str,
        rest_url: str,
        store: Optional[CredentialStore] = None,
        library: Optional[QueryLibrary] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the client, which sends nothing and reads no token.

        Args:
            graphql_url (str): The address of the GraphQL endpoint.
            rest_url (str): The address that REST paths are added to.
            store (Optional[CredentialStore]): The credential store, a new one by default.
            library (Optional[QueryLibrary]): The GraphQL documents, the packaged ones by default.
            logger (Optional[Logger]): The logger of the class.
        """
        self.graphql_url = graphql_url
        self.rest_url = rest_url
        self.store = store if store is not None else CredentialStore()
        self.library = library if library is not None else QueryLibrary()
        self.granted_scopes: Optional[List[str]] = None
        self.requests_sent = 0
        self.bearer: Optional[str] = None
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

    def _parse(self, text: str) -> JsonValue:
        """Parse the body of an answer.

        Args:
            text (str): The body.

        Returns:
            JsonValue: The parsed JSON, None when the body is empty or is not JSON.
        """
        if not text.strip():
            return None
        try:
            parsed: JsonValue = json.loads(text)
        except ValueError:
            self.logger.debug("The answer is not JSON.")
            return None
        return parsed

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

    def _rate_wait(self, status: int, headers: Dict[str, str], payload: JsonValue) -> Optional[float]:
        """Tell whether an answer is a rate limit, and how long to wait.

        Args:
            status (int): The HTTP status.
            headers (Dict[str, str]): The headers, with lower-case names.
            payload (JsonValue): The parsed answer.

        Returns:
            Optional[float]: The seconds to wait, None when the answer is no rate limit.
        """
        retry_after = headers.get("retry-after")
        wait = 0.0
        if retry_after is not None:
            try:
                wait = max(float(retry_after), 0.0)
            except ValueError:
                self.logger.debug("The Retry-After header is not a number.")
        limited = status in (403, 429) and (retry_after is not None or headers.get("x-ratelimit-remaining") == "0")
        first = self._first_error(payload)
        if limited or (first is not None and first.get("type") == "RATE_LIMITED"):
            self.logger.debug("The answer is a rate limit, to wait %.1f s.", wait)
            return wait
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

    def _authorization(self, operation: str) -> str:
        """Read the token at the first request.

        Args:
            operation (str): The adapter operation.

        Returns:
            str: The ``Authorization`` header.

        Raises:
            SEProjectToolUnauthorizedError: When the store has no token.
        """
        if self.bearer is None:
            try:
                token = self.store.read_token(self.CREDENTIAL)
            except (SECredentialMissingError, SECredentialKeyringError) as error:
                cause = f"No token is available for the github credential ({type(error).__name__})."
                self.logger.error("%s failed %s: %s", self.ADAPTER_ID, operation, cause)
                raise SEProjectToolUnauthorizedError(
                    self.ADAPTER_ID,
                    operation,
                    cause,
                    "Set the variable HSCAFFOLD_GITHUB_TOKEN, or run hscaffold credentials set github.",
                ) from error
            self.bearer = f"bearer {token.secret()}"
            self.logger.debug("Read the github token.")
        return self.bearer

    def _attempt(
        self, operation: str, method: str, url: str, body: Optional[Dict[str, JsonValue]]
    ) -> Tuple[int, Dict[str, str], str]:
        """Send one HTTP request.

        Args:
            operation (str): The adapter operation.
            method (str): The HTTP method.
            url (str): The address.
            body (Optional[Dict[str, JsonValue]]): The JSON body, None for none.

        Returns:
            Tuple[int, Dict[str, str], str]: The status, the headers with lower-case names and the body.

        Raises:
            SEProjectToolUnreachableError: When there is no answer.
        """
        headers = {
            "Authorization": self._authorization(operation),
            "Content-Type": "application/json",
            "Accept": "application/vnd.github+json",
            "User-Agent": self.USER_AGENT,
        }
        data = json.dumps(body).encode("utf-8") if body is not None else None
        request = Request(url, data=data, headers=headers, method=method)  # noqa: S310
        self.requests_sent += 1
        self.logger.debug("Sending %s %s for %s.", method, url, operation)
        try:
            with urlopen(request, timeout=self.TIMEOUT_S) as response:  # noqa: S310
                status = int(response.status)
                answered = {key.lower(): value for key, value in response.headers.items()}
                text = response.read().decode("utf-8", errors="replace")
        except HTTPError as error:
            status = int(error.code)
            answered = {key.lower(): value for key, value in error.headers.items()}
            try:
                text = error.read().decode("utf-8", errors="replace")
            except OSError:
                text = ""
        except OSError as error:
            cause = f"GitHub did not answer ({type(error).__name__})."
            self.logger.error("%s failed %s: %s", self.ADAPTER_ID, operation, cause)
            raise SEProjectToolUnreachableError(
                self.ADAPTER_ID, operation, cause, "Check the network and the site, then try again."
            ) from error
        scopes = answered.get("x-oauth-scopes")
        self.granted_scopes = (
            [item.strip() for item in scopes.split(",") if item.strip()] if scopes is not None else None
        )
        return status, answered, text

    def _send(self, operation: str, method: str, url: str, body: Optional[Dict[str, JsonValue]]) -> JsonValue:
        """Send a request, retrying a rate limit, and check its HTTP status.

        Args:
            operation (str): The adapter operation.
            method (str): The HTTP method.
            url (str): The address.
            body (Optional[Dict[str, JsonValue]]): The JSON body, None for none.

        Returns:
            JsonValue: The parsed answer, None when it is empty.

        Raises:
            SEProjectToolRateLimitedError: When the rate limit lasts through every retry.
            SEProjectToolError: When the status is a failure.
        """
        retries = 0
        while True:
            status, headers, text = self._attempt(operation, method, url, body)
            payload = self._parse(text)
            wait = self._rate_wait(status, headers, payload)
            if wait is None:
                failure = self._status_failure(status, payload)
                if failure is not None:
                    self.logger.error("%s failed %s: %s", self.ADAPTER_ID, operation, failure[1])
                    raise failure[0](self.ADAPTER_ID, operation, failure[1], failure[2])
                return payload
            if retries >= self.RETRIES_MAX:
                cause = "GitHub still rate-limits the calls after several retries."
                self.logger.error("%s failed %s: %s", self.ADAPTER_ID, operation, cause)
                raise SEProjectToolRateLimitedError(self.ADAPTER_ID, operation, cause, "Wait a while, then try again.")
            retries += 1
            seconds = min(wait, self.WAIT_S_MAX)
            self.logger.warning("GitHub rate-limits %s, so it waits %.1f s (retry %d).", operation, seconds, retries)
            time.sleep(seconds)

    def _checked(self, operation: str, name: str, body: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Send a GraphQL request and check its ``errors`` and its data.

        Args:
            operation (str): The adapter operation.
            name (str): The operation name of the document.
            body (Dict[str, JsonValue]): The JSON body.

        Returns:
            Dict[str, JsonValue]: The ``data`` object.

        Raises:
            SEProjectToolError: When the answer holds an error or no data.
        """
        payload = self._send(operation, "POST", self.graphql_url, body)
        failure = self._graphql_failure(payload)
        if failure is None:
            data = payload.get("data") if isinstance(payload, dict) else None
            if isinstance(data, dict):
                return data
            failure = (SEProjectToolRefusedError, f"GitHub answered {name} with no data.", "Try again later.")
        self.logger.error("%s failed %s: %s", self.ADAPTER_ID, operation, failure[1])
        raise failure[0](self.ADAPTER_ID, operation, failure[1], failure[2])

    ############################
    # Publicly Exposed Methods #
    ############################

    def graphql(self, operation: str, name: str, variables: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Run one GraphQL document.

        Args:
            operation (str): The adapter operation that errors and logs name, such as ``move_item``.
            name (str): The operation name of the document, such as ``Viewer``.
            variables (Dict[str, JsonValue]): The variables of the document.

        Returns:
            Dict[str, JsonValue]: The ``data`` object of the answer.
        """
        body: Dict[str, JsonValue] = {
            "query": self.library.document(name),
            "variables": variables,
            "operationName": name,
        }
        data = self._checked(operation, name, body)
        self.logger.debug("GitHub answered %s.", name)
        return data

    def rest(self, operation: str, method: str, path: str, body: Optional[Dict[str, JsonValue]] = None) -> JsonValue:
        """Call one REST endpoint.

        Args:
            operation (str): The adapter operation that errors and logs name.
            method (str): The HTTP method.
            path (str): The path, starting with ``/repos/``.
            body (Optional[Dict[str, JsonValue]]): The JSON body, None for none.

        Returns:
            JsonValue: The parsed answer, None when it is empty.
        """
        payload = self._send(operation, method, self.rest_url + path, body)
        self.logger.debug("GitHub answered %s %s.", method, path)
        return payload

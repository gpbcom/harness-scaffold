from __future__ import annotations

# Standard library imports
import json
import time
from http.client import HTTPException, HTTPResponse
from logging import Logger, getLogger
from typing import ClassVar, Dict, Generic, Optional, Tuple, Type, TypeVar, Union
from urllib.error import HTTPError
from urllib.request import Request, urlopen

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.exception import SECredentialKeyringError, SECredentialMissingError
from hscaffold.core.credential.store import CredentialStore
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.core.credential.token.token import CredentialToken
from hscaffold.model.extension.adapter.git.exception import SEGitHostError
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolError

ErrorT = TypeVar("ErrorT", SEGitHostError, SEProjectToolError)


class HttpClient(Generic[ErrorT]):
    """Base class of the HTTP clients of the adapters: the token, the sending, the retries and the waits.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id the errors name.
        SERVICE (ClassVar[str]): The name of the service, as a person reads it.
        CREDENTIAL (ClassVar[CredentialName]): The credential the token is read from.
        TIMEOUT_S (ClassVar[float]): The default timeout of one request, in seconds.
        RETRIES_MAX (ClassVar[int]): The default number of times a request is sent again.
        RETRY_WAIT_S (ClassVar[float]): The default wait before a retry when the service names none, in seconds.
        RETRY_WAIT_S_MAX (ClassVar[float]): The longest wait a service may ask for, in seconds.
        CREDENTIAL_CAUSE (ClassVar[str]): The cause of a missing token.
        CREDENTIAL_ACTION (ClassVar[str]): What a person does about a missing or refused token.
        UNREACHABLE_CAUSE (ClassVar[str]): The cause of a request with no answer.
        UNREACHABLE_ACTION (ClassVar[str]): What a person does about a request with no answer.
        RATE_CAUSE (ClassVar[str]): The cause of a rate limit that outlasts the retries.
        RATE_ACTION (ClassVar[str]): What a person does about a rate limit.
        NOT_JSON_CAUSE (ClassVar[str]): The cause of an answer that is not JSON.
        NOT_JSON_ACTION (ClassVar[str]): What a person does about an answer that is not JSON.
        RATE_LIMITED (Type[ErrorT]): The error of a rate limit that outlasts the retries.
        REFUSED (Type[ErrorT]): The error of a refused call.
        UNAUTHORIZED (Type[ErrorT]): The error of a missing or refused token.
        UNREACHABLE (Type[ErrorT]): The error of a service that does not answer.
        adapter_id (str): The id the errors name, ``ADAPTER_ID`` unless a subclass sets another.
        address (str): The address of the service, without a trailing slash.
        store (CredentialStore): The store the token is read from.
        timeout_s (float): The timeout of one request, in seconds.
        retries_max (int): The number of times a request is sent again.
        retry_wait_s (float): The wait before a retry when the service names none, in seconds.
        requests_sent (int): The number of requests sent so far, retries included.
        token (Optional[str]): The token, read at the first request and kept in memory.
        logger (Logger): Logger of the client.

    Notes:
        - **The token, the headers and the address of a request are never logged or put in an error,** as an address
          may hold a token.
        - The texts of the errors are templates: ``{service}``, ``{operation}``, ``{address}``, ``{credential}`` and
          ``{variable}`` are always filled in, and each text has its own values besides.
        - A subclass says when a request is sent again in ``_wait_s``, and reads the status of the answer itself.
    """

    ADAPTER_ID: ClassVar[str]
    SERVICE: ClassVar[str]
    CREDENTIAL: ClassVar[CredentialName]
    TIMEOUT_S: ClassVar[float] = 30.0
    RETRIES_MAX: ClassVar[int] = 3
    RETRY_WAIT_S: ClassVar[float] = 1.0
    RETRY_WAIT_S_MAX: ClassVar[float] = 60.0
    CREDENTIAL_CAUSE: ClassVar[str] = "No {credential} token in {variable} nor in the keyring."
    CREDENTIAL_ACTION: ClassVar[str] = "Run hscaffold credentials set {credential}, or set {variable}."
    UNREACHABLE_CAUSE: ClassVar[str] = "Cannot reach {service} for {operation}: {problem}."
    UNREACHABLE_ACTION: ClassVar[str] = "Check the network, then try again."
    RATE_CAUSE: ClassVar[str] = "{service} still rate-limits the calls after {retries} retries."
    RATE_ACTION: ClassVar[str] = "Wait for the limit to reset, then try again."
    NOT_JSON_CAUSE: ClassVar[str] = "The {service} answer is not JSON."
    NOT_JSON_ACTION: ClassVar[str] = "Check the address of {service}, then try again."
    RATE_LIMITED: Type[ErrorT]
    REFUSED: Type[ErrorT]
    UNAUTHORIZED: Type[ErrorT]
    UNREACHABLE: Type[ErrorT]

    def __init__(
        self,
        address: str,
        store: Optional[CredentialStore] = None,
        timeout_s: Optional[float] = None,
        retries_max: Optional[int] = None,
        retry_wait_s: Optional[float] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the client, which makes no call and reads no credential.

        Args:
            address (str): The address of the service.
            store (Optional[CredentialStore]): The credential store, a default one when ``None``.
            timeout_s (Optional[float]): The timeout of a request in seconds, ``TIMEOUT_S`` when ``None``.
            retries_max (Optional[int]): The number of retries, ``RETRIES_MAX`` when ``None``.
            retry_wait_s (Optional[float]): The wait before a retry in seconds, ``RETRY_WAIT_S`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.adapter_id = self.ADAPTER_ID
        self.address = address.rstrip("/")
        self.store = store if store is not None else CredentialStore()
        self.timeout_s = timeout_s if timeout_s is not None else self.TIMEOUT_S
        self.retries_max = retries_max if retries_max is not None else self.RETRIES_MAX
        self.retry_wait_s = retry_wait_s if retry_wait_s is not None else self.RETRY_WAIT_S
        self.requests_sent = 0
        self.token: Optional[str] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _text(self, template: str, operation: str, **values: Union[str, int]) -> str:
        """Fill in one text of an error.

        Args:
            template (str): The text, with its values between braces.
            operation (str): The operation that failed.
            **values (Union[str, int]): The values of this text, which win over the ones always filled in.

        Returns:
            str: The text.
        """
        self.logger.debug("Writing the text of an error of %s.", operation)
        filled: Dict[str, Union[str, int]] = {
            "service": self.SERVICE,
            "operation": operation,
            "address": self.address,
            "credential": self.CREDENTIAL.value,
            "variable": CredentialToken.variable_of(self.CREDENTIAL),
            **values,
        }
        return template.format(**filled)

    def _unsupported(self, error_type: Type[ErrorT], operation: str, cause: str, action: str) -> ErrorT:
        """Log a failure and build its error, for ``raise self._unsupported(...)``.

        Args:
            error_type (Type[ErrorT]): The class of the error.
            operation (str): The operation that failed.
            cause (str): The sentence that names what went wrong.
            action (str): The sentence that says what to do next.

        Returns:
            ErrorT: The error, to raise.
        """
        self.logger.error("%s operation %s failed: %s.", self.SERVICE, operation, error_type.__name__)
        return error_type(self.adapter_id, operation, cause, action)

    def _secret(self, operation: str, name: CredentialName) -> str:
        """Read one secret from the store.

        Args:
            operation (str): The operation that needs it.
            name (CredentialName): The credential.

        Returns:
            str: The secret.

        Raises:
            ErrorT: ``UNAUTHORIZED``, if the store holds no such credential or its keyring fails.
        """
        self.logger.debug("Reading the %s credential for %s.", name.value, operation)
        try:
            return self.store.read_token(name).secret()
        except (SECredentialMissingError, SECredentialKeyringError) as error:
            names = {"credential": name.value, "variable": CredentialToken.variable_of(name)}
            raise self._unsupported(
                self.UNAUTHORIZED,
                operation,
                self._text(self.CREDENTIAL_CAUSE, operation, problem=type(error).__name__, **names),
                self._text(self.CREDENTIAL_ACTION, operation, **names),
            ) from error

    def _token(self, operation: str) -> str:
        """Return the token, reading it from the store the first time.

        Args:
            operation (str): The operation that needs it.

        Returns:
            str: The token.
        """
        if self.token is None:
            self.logger.debug("The %s token is not read yet.", self.SERVICE)
            self.token = self._secret(operation, self.CREDENTIAL)
        return self.token

    def _asked_wait_s(self, headers: Dict[str, str], otherwise_s: float) -> float:
        """Return the wait the ``Retry-After`` header asks for, within its bounds.

        Args:
            headers (Dict[str, str]): The headers of the answer, with lower-case names.
            otherwise_s (float): The wait when the header is missing or is not a number, in seconds.

        Returns:
            float: The wait, in seconds, from zero to ``RETRY_WAIT_S_MAX``.
        """
        wait_s = otherwise_s
        header = headers.get("retry-after")
        if header is not None:
            try:
                wait_s = float(header.strip())
            except ValueError:
                self.logger.debug("The Retry-After header is not a number of seconds.")
        return max(0.0, min(wait_s, self.RETRY_WAIT_S_MAX))

    def _wait_s(self, status: int, headers: Dict[str, str], raw: bytes, retries: int) -> Optional[float]:
        """Return the wait before the request is sent again, or ``None`` when it is not.

        Args:
            status (int): The HTTP status.
            headers (Dict[str, str]): The headers of the answer, with lower-case names.
            raw (bytes): The body of the answer, for the services that name a rate limit there.
            retries (int): The number of retries already made.

        Returns:
            Optional[float]: The wait in seconds after a rate limit, ``None`` for any other answer.
        """
        return self._asked_wait_s(headers, self.retry_wait_s) if status == 429 else None

    def _exhausted(self, operation: str, status: int, retries: int) -> Tuple[Type[ErrorT], str, str]:
        """Say which error ends a request that every retry left without an answer.

        Args:
            operation (str): The operation that failed.
            status (int): The HTTP status of the last answer.
            retries (int): The number of retries made.

        Returns:
            Tuple[Type[ErrorT], str, str]: The class of the error, its cause and its action.
        """
        self.logger.debug("%s answered %d after %d retries.", self.SERVICE, status, retries)
        cause = self._text(self.RATE_CAUSE, operation, retries=retries, requests=retries + 1)
        return self.RATE_LIMITED, cause, self.RATE_ACTION

    def _exchange(
        self, operation: str, method: str, url: str, headers: Dict[str, str], data: Optional[bytes]
    ) -> Tuple[int, Dict[str, str], bytes]:
        """Send one request once.

        Args:
            operation (str): The operation the errors name.
            method (str): The HTTP method.
            url (str): The address.
            headers (Dict[str, str]): The headers.
            data (Optional[bytes]): The body, if any.

        Returns:
            Tuple[int, Dict[str, str], bytes]: The HTTP status, the headers with lower-case names, and the body.

        Raises:
            ErrorT: ``UNREACHABLE``, if there is no connection, no DNS, a timeout or a cut answer.
        """
        self.requests_sent += 1
        self.logger.debug("Sending %s to %s for %s.", method, self.SERVICE, operation)
        request = Request(url, data=data, headers=headers, method=method)
        answer: Union[HTTPResponse, HTTPError]
        try:
            try:
                answer = urlopen(request, timeout=self.timeout_s)
            except HTTPError as error:
                answer = error
            with answer:
                answered = {name.lower(): value for name, value in answer.headers.items()}
                return int(answer.status or 0), answered, answer.read()
        except (OSError, HTTPException) as error:
            raise self._unsupported(
                self.UNREACHABLE,
                operation,
                self._text(self.UNREACHABLE_CAUSE, operation, problem=type(error).__name__),
                self._text(self.UNREACHABLE_ACTION, operation),
            ) from error

    def _send(
        self, operation: str, method: str, url: str, headers: Dict[str, str], data: Optional[bytes] = None
    ) -> Tuple[int, Dict[str, str], bytes]:
        """Send one request, again after each wait the service asks for.

        Args:
            operation (str): The operation the errors name.
            method (str): The HTTP method.
            url (str): The address.
            headers (Dict[str, str]): The headers.
            data (Optional[bytes]): The body, if any.

        Returns:
            Tuple[int, Dict[str, str], bytes]: The HTTP status, the headers with lower-case names, and the body.

        Raises:
            ErrorT: ``RATE_LIMITED``, if the service still asks to wait after the last retry.
        """
        retries = 0
        while True:
            status, answered, raw = self._exchange(operation, method, url, headers, data)
            wait_s = self._wait_s(status, answered, raw, retries)
            if wait_s is None:
                self.logger.debug("%s answered %d to %s for %s.", self.SERVICE, status, method, operation)
                return status, answered, raw
            if retries >= self.retries_max:
                error_type, cause, action = self._exhausted(operation, status, retries)
                raise self._unsupported(error_type, operation, cause, action)
            retries += 1
            self.logger.warning(
                "%s answered %d to %s, retry %d of %d in %.1f s.",
                self.SERVICE,
                status,
                operation,
                retries,
                self.retries_max,
                wait_s,
            )
            time.sleep(wait_s)

    def _loaded(self, raw: bytes) -> JsonValue:
        """Parse a body that may not be JSON, such as the one of an error.

        Args:
            raw (bytes): The body.

        Returns:
            JsonValue: The parsed JSON, ``None`` for a body that is empty or is not JSON.
        """
        try:
            loaded: JsonValue = json.loads(raw.decode("utf-8")) if raw.strip() else None
        except ValueError:
            self.logger.debug("The body is not JSON.")
            return None
        return loaded

    def _decoded(self, operation: str, status: int, raw: bytes) -> JsonValue:
        """Parse the body of a successful answer.

        Args:
            operation (str): The operation the errors name.
            status (int): The HTTP status.
            raw (bytes): The body.

        Returns:
            JsonValue: The parsed JSON, ``None`` for an empty body.

        Raises:
            ErrorT: ``REFUSED``, if the body is not JSON.
        """
        self.logger.debug("Reading the answer of status %d to %s.", status, operation)
        try:
            decoded: JsonValue = json.loads(raw.decode("utf-8")) if raw.strip() else None
        except ValueError as error:
            raise self._unsupported(
                self.REFUSED,
                operation,
                self._text(self.NOT_JSON_CAUSE, operation, status=status),
                self._text(self.NOT_JSON_ACTION, operation),
            ) from error
        return decoded

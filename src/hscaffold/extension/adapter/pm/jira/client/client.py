from __future__ import annotations

# Standard library imports
import base64
import json
import time
from http.client import HTTPException
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, NoReturn, Optional, Tuple, Union
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)


class JiraClient:
    """Make the HTTP calls of the Jira adapter with the standard library.

    Attributes:
        API (ClassVar[str]): The REST path below the site.
        TIMEOUT_S (ClassVar[float]): The timeout of one call, in seconds.
        RETRY_MAX (ClassVar[int]): The most retries after a rate limit.
        RETRY_WAIT_DEFAULT_S (ClassVar[float]): The wait when Jira gives none, in seconds.
        RETRY_WAIT_S_MAX (ClassVar[float]): The longest wait before a retry, in seconds.
        CREDENTIAL (ClassVar[str]): The name of the credential that holds the token.
        SET_COMMAND (ClassVar[str]): The command that stores the token.
        VARIABLE (ClassVar[str]): The environment variable that holds the token.
        site (str): The address of the Jira site, without a trailing slash.
        adapter_id (str): The id of the adapter, as the errors name it.
        basic (str): The base64 of the email and the token, never logged.
        logger (Logger): Logger of the class.

    Notes:
        - **Neither the email nor the token is logged or quoted in an error.**
    """

    API: ClassVar[str] = "/rest/api/3"
    TIMEOUT_S: ClassVar[float] = 30.0
    RETRY_MAX: ClassVar[int] = 3
    RETRY_WAIT_DEFAULT_S: ClassVar[float] = 1.0
    RETRY_WAIT_S_MAX: ClassVar[float] = 30.0
    CREDENTIAL: ClassVar[str] = "jira"
    SET_COMMAND: ClassVar[str] = "hscaffold credentials set jira"
    VARIABLE: ClassVar[str] = "HSCAFFOLD_JIRA_TOKEN"

    def __init__(
        self,
        site: str,
        email: str,
        token: str,
        adapter_id: str = "jira",
        logger: Optional[Logger] = None,
    ) -> None:
        """Create one client.

        Args:
            site (str): The address of the Jira site.
            email (str): The account email.
            token (str): The API token.
            adapter_id (str): The id of the adapter, as the errors name it.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.site = site.rstrip("/")
        self.adapter_id = adapter_id
        raw = f"{email}:{token}".encode()
        self.basic = base64.b64encode(raw).decode("ascii")
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unsupported(self, error_type: type, operation: str, cause: str, action: str) -> SEProjectToolError:
        """Log and build one adapter error.

        Args:
            error_type (type): The ``SEProjectTool*Error`` class.
            operation (str): The operation that failed.
            cause (str): One sentence that names what went wrong.
            action (str): One sentence that says what to do next.

        Returns:
            SEProjectToolError: The error to raise.
        """
        self.logger.error("Jira operation %s failed: %s.", operation, error_type.__name__)
        built: SEProjectToolError = error_type(self.adapter_id, operation, cause, action)
        return built

    def _reason(self, raw: bytes) -> str:
        """Read Jira's own reason from an error body.

        Args:
            raw (bytes): The body.

        Returns:
            str: The ``errorMessages`` entries and the ``errors`` values joined, or an empty text.
        """
        try:
            body: JsonValue = json.loads(raw.decode("utf-8")) if raw else None
        except ValueError:
            self.logger.debug("The error body is not JSON.")
            return ""
        if not isinstance(body, dict):
            return ""
        texts: List[str] = []
        messages = body.get("errorMessages")
        if isinstance(messages, list):
            texts.extend(str(message) for message in messages)
        errors = body.get("errors")
        if isinstance(errors, dict):
            texts.extend(str(message) for message in errors.values())
        return " ".join(texts)

    def _wait_s(self, error: HTTPError) -> float:
        """Say how long to wait before retrying a rate limit.

        Args:
            error (HTTPError): The 429 answer.

        Returns:
            float: The ``Retry-After`` seconds, or the default, at most ``RETRY_WAIT_S_MAX``.
        """
        wait_s = self.RETRY_WAIT_DEFAULT_S
        header = error.headers.get("Retry-After") if error.headers else None
        if header is not None:
            try:
                wait_s = float(header.strip())
            except ValueError:
                self.logger.debug("The Retry-After header is not a number.")
        bounded = max(0.0, min(wait_s, self.RETRY_WAIT_S_MAX))
        self.logger.debug("Waiting %.1f s before the retry.", bounded)
        return bounded

    def _failure(self, operation: str, error: HTTPError, needs: Tuple[str, ...] = ()) -> NoReturn:
        """Raise the error of an HTTP status that ends the call.

        Args:
            operation (str): The operation that failed.
            error (HTTPError): The HTTP error.
            needs (Tuple[str, ...]): The Jira permissions the operation needs, named on a 403.

        Raises:
            SEProjectToolUnauthorizedError: On a 401 or a 403.
            SEProjectToolRefusedError: On any other status.
        """
        status = error.code
        self.logger.debug("Jira answered with status %d.", status)
        if status == 403 and needs:
            names = ", ".join(needs)
            raise self._unsupported(
                SEProjectToolUnauthorizedError,
                operation,
                f"Jira refused the {self.CREDENTIAL} credential with status {status} for {operation}, "
                f"which needs the permissions {names}.",
                f"Run {self.SET_COMMAND}, or set {self.VARIABLE}, with a token that has the permissions {names}.",
            ) from error
        if status in (401, 403):
            raise self._unsupported(
                SEProjectToolUnauthorizedError,
                operation,
                f"Jira refused the {self.CREDENTIAL} credential with status {status}.",
                f"Run {self.SET_COMMAND}, or set {self.VARIABLE}, with a token that has the permission.",
            ) from error
        reason = self._reason(error.read())
        cause = (
            f"Jira refused the call with status {status}: {reason}"
            if reason
            else (f"Jira refused the call with status {status}.")
        )
        raise self._unsupported(
            SEProjectToolRefusedError,
            operation,
            cause if cause.endswith(".") else cause + ".",
            "Check the call, the project settings and the token permissions.",
        ) from error

    def _once(self, operation: str, method: str, url: str, data: Optional[bytes]) -> Union[HTTPError, JsonValue]:
        """Send one request and decode its answer.

        Args:
            operation (str): The operation that calls.
            method (str): The HTTP method.
            url (str): The address.
            data (Optional[bytes]): The UTF-8 JSON body, if any.

        Returns:
            Union[HTTPError, JsonValue]: The HTTP error Jira answered, or the decoded body.

        Raises:
            SEProjectToolUnreachableError: If Jira cannot be reached.
            SEProjectToolRefusedError: If the answer is not JSON.
        """
        headers = {"Authorization": self.authorization, "Accept": "application/json"}
        if data is not None:
            headers["Content-Type"] = "application/json"
        self.logger.debug("Sending %s %s.", method, urlsplit(url).path)
        request = Request(url, data=data, headers=headers, method=method)  # noqa: S310
        try:
            with urlopen(request, timeout=self.TIMEOUT_S) as response:  # noqa: S310
                raw = response.read()
        except HTTPError as error:
            return error
        except (URLError, OSError, HTTPException) as error:
            raise self._unsupported(
                SEProjectToolUnreachableError,
                operation,
                f"Cannot reach Jira at {urlsplit(self.site).netloc} for {operation}: {type(error).__name__}.",
                "Check the network and the Jira site, then try again.",
            ) from error
        try:
            decoded: JsonValue = json.loads(raw.decode("utf-8")) if raw.strip() else None
        except ValueError as error:
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                "The Jira answer is not JSON.",
                "Check the Jira site address, then try again.",
            ) from error
        return decoded

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def authorization(self) -> str:
        """Return the value of the HTTP header that carries the credentials.

        Returns:
            str: ``Basic`` followed by the base64 of the email and the token.
        """
        return "Basic " + self.basic

    def request(
        self,
        operation: str,
        method: str,
        path: str,
        query: Optional[Dict[str, str]] = None,
        body: Optional[JsonValue] = None,
        needs: Tuple[str, ...] = (),
    ) -> JsonValue:
        """Make one REST call, retrying a rate limit a bounded number of times.

        Args:
            operation (str): The operation that calls.
            method (str): The HTTP method.
            path (str): The path below the REST API.
            query (Optional[Dict[str, str]]): The query parameters, if any.
            body (Optional[JsonValue]): The JSON body, if any.
            needs (Tuple[str, ...]): The Jira permissions the operation needs, named when Jira answers 403.

        Returns:
            JsonValue: The decoded answer, ``None`` for an empty one.

        Raises:
            SEProjectToolUnauthorizedError: On a 401 or a 403.
            SEProjectToolRateLimitedError: If the rate limit lasts through every retry.
            SEProjectToolRefusedError: On any other status of 400 or more.
            SEProjectToolUnreachableError: If Jira cannot be reached.
        """
        url = self.site + self.API + path
        if query:
            url += "?" + urlencode(query)
        data = json.dumps(body).encode("utf-8") if body is not None else None
        self.logger.debug("Jira %s %s for %s.", method, path, operation)
        retries = 0
        while True:
            outcome = self._once(operation, method, url, data)
            if not isinstance(outcome, HTTPError):
                return outcome
            if outcome.code != 429:
                self._failure(operation, outcome, needs)
            if retries >= self.RETRY_MAX:
                raise self._unsupported(
                    SEProjectToolRateLimitedError,
                    operation,
                    f"Jira at {urlsplit(self.site).netloc} still rate-limits the calls after {retries} retries.",
                    "Wait for the limit to reset, then try again.",
                ) from outcome
            wait_s = self._wait_s(outcome)
            retries += 1
            self.logger.warning("Rate limited by Jira, retry %d of %d in %.1f s.", retries, self.RETRY_MAX, wait_s)
            outcome.close()
            time.sleep(wait_s)

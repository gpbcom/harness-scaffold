from __future__ import annotations

# Standard library imports
import base64
import json
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple
from urllib.parse import urlencode, urlsplit

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.http.pm import ProjectToolClient
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
)


class JiraClient(ProjectToolClient):
    """Make the HTTP calls of the Jira adapter with the standard library.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter, as the errors name it.
        SERVICE (ClassVar[str]): The name of the tool, as a person reads it.
        CREDENTIAL (ClassVar[CredentialName]): The credential that holds the email and the token.
        API (ClassVar[str]): The REST path below the site.
        RETRY_WAIT_S_MAX (ClassVar[float]): The longest wait before a retry, in seconds.
        DENIED_ACTION (ClassVar[str]): What a person does about a refused credential.
        UNREACHABLE_CAUSE (ClassVar[str]): The cause of a request with no answer.
        UNREACHABLE_ACTION (ClassVar[str]): What a person does about a request with no answer.
        RATE_CAUSE (ClassVar[str]): The cause of a rate limit that outlasts the retries.
        NOT_JSON_ACTION (ClassVar[str]): What a person does about an answer that is not JSON.
        site (str): The address of the Jira site, without a trailing slash.
        adapter_id (str): The id of the adapter, as the errors name it.
        basic (str): The header that signs in, never logged: the base64 of the email and the token.
        logger (Logger): Logger of the class.

    Notes:
        - **Neither the email nor the token is logged or quoted in an error.**
        - The adapter reads the credential, as Jira's holds an email beside the token.
    """

    ADAPTER_ID: ClassVar[str] = "jira"
    SERVICE: ClassVar[str] = "Jira"
    CREDENTIAL: ClassVar[CredentialName] = CredentialName.JIRA
    API: ClassVar[str] = "/rest/api/3"
    RETRY_WAIT_S_MAX: ClassVar[float] = 30.0
    DENIED_ACTION: ClassVar[str] = (
        "Run hscaffold credentials set {credential}, or set {variable}, with a token that has the {needed}."
    )
    UNREACHABLE_CAUSE: ClassVar[str] = "Cannot reach Jira at {address} for {operation}: {problem}."
    UNREACHABLE_ACTION: ClassVar[str] = "Check the network and the Jira site, then try again."
    RATE_CAUSE: ClassVar[str] = "Jira at {address} still rate-limits the calls after {retries} retries."
    NOT_JSON_ACTION: ClassVar[str] = "Check the Jira site address, then try again."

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
        super().__init__(urlsplit(site).netloc)
        self.site = site.rstrip("/")
        self.adapter_id = adapter_id
        self.basic = "Basic " + base64.b64encode(f"{email}:{token}".encode()).decode("ascii")
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _reason(self, body: JsonValue) -> str:
        """Join the messages of an error answer.

        Args:
            body (JsonValue): The parsed body, ``None`` when it is not JSON.

        Returns:
            str: The ``errorMessages`` then the ``errors`` of the body, or an empty text.
        """
        self.logger.debug("Reading the messages of an error answer.")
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
            SEProjectToolRefusedError: On any other status of 400 or more.
        """
        url = self.site + self.API + path
        if query:
            url += "?" + urlencode(query)
        data = json.dumps(body).encode("utf-8") if body is not None else None
        self.logger.debug("Jira %s %s for %s.", method, path, operation)
        headers = {"Authorization": self.basic, "Accept": "application/json"}
        if data is not None:
            headers["Content-Type"] = "application/json"
        status, _, raw = await self._send_async(operation, method, url, headers, data)
        if 200 <= status < 300:
            return self._decoded(operation, status, raw)
        if status in (401, 403):
            named = "permissions " + ", ".join(needs) if status == 403 and needs else ""
            raise self._unsupported(
                SEProjectToolUnauthorizedError,
                operation,
                f"Jira refused the jira credential with status {status}"
                + (f" for {operation}, which needs the {named}." if named else "."),
                self._text(self.DENIED_ACTION, operation, needed=named or "permission"),
            )
        reason = self._reason(self._loaded(raw)).rstrip(".")
        raise self._unsupported(
            SEProjectToolRefusedError,
            operation,
            f"Jira refused the call with status {status}" + (f": {reason}." if reason else "."),
            "Check the call, the project settings and the token permissions.",
        )

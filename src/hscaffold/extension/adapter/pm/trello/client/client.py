from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Set, Tuple, Type
from urllib.parse import quote, urlencode

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.http.pm import ProjectToolClient
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
)


class TrelloApi(ProjectToolClient):
    """Sends one call to Trello's REST API with the credentials of the store.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter, carried by every error.
        SERVICE (ClassVar[str]): The name of the tool, as a person reads it.
        CREDENTIAL (ClassVar[CredentialName]): The credential that holds the API token.
        KEY_CREDENTIAL (ClassVar[CredentialName]): The credential that holds the API key.
        BASE_URL (ClassVar[str]): The address of Trello's REST API.
        RETRIES_MAX (ClassVar[int]): The number of times a rate-limited call is sent again.
        RETRY_WAIT_S (ClassVar[float]): The default wait, in seconds, times the number of the retry.
        CREDENTIAL_CAUSE (ClassVar[str]): The cause of a missing credential.
        UNREACHABLE_CAUSE (ClassVar[str]): The cause of a request with no answer.
        UNREACHABLE_ACTION (ClassVar[str]): What a person does about a request with no answer.
        RATE_CAUSE (ClassVar[str]): The cause of a rate limit that outlasts the retries.
        RATE_ACTION (ClassVar[str]): What a person does about a rate limit.
        NOT_JSON_CAUSE (ClassVar[str]): The cause of an answer that is not JSON.
        NOT_JSON_ACTION (ClassVar[str]): What a person does about an answer that is not JSON.
        REASON_CHARS_MAX (ClassVar[int]): The characters of Trello's answer that an error quotes.
        PERMISSIONS (ClassVar[Tuple[str, ...]]): The permissions a token may grant.
        MASK (ClassVar[str]): The text that replaces a secret in a quoted reason.
        key (Optional[str]): The API key, cached at the first call.
        logger (Logger): Logger of the class.

    Notes:
        - **The key and the token are sent in the ``Authorization`` header, never in a query string or a body, and
          never logged or quoted.**
        - ``permissions`` also puts the token in the path of ``GET /tokens/<token>``, as Trello's API asks: that
          address is never logged and never quoted in an error.
        - The parameters of a POST or a PUT go in a UTF-8 form body, so that a long card description is no part of
          the address. Those of a GET or a DELETE go in the query string.
        - A credential with a line break, a control character or a non-ASCII character is refused before any
          address or header is built.
    """

    ADAPTER_ID: ClassVar[str] = "trello"
    SERVICE: ClassVar[str] = "Trello"
    CREDENTIAL: ClassVar[CredentialName] = CredentialName.TRELLO
    KEY_CREDENTIAL: ClassVar[CredentialName] = CredentialName.TRELLO_KEY
    BASE_URL: ClassVar[str] = "https://api.trello.com/1"
    RETRIES_MAX: ClassVar[int] = 2
    RETRY_WAIT_S: ClassVar[float] = 2.0
    CREDENTIAL_CAUSE: ClassVar[str] = "No {credential} credential is available for Trello."
    UNREACHABLE_CAUSE: ClassVar[str] = "Trello could not be reached for {operation}."
    UNREACHABLE_ACTION: ClassVar[str] = "Check the network and retry."
    RATE_CAUSE: ClassVar[str] = "Trello rate-limited {operation} {requests} times."
    RATE_ACTION: ClassVar[str] = "Wait a few seconds and retry."
    NOT_JSON_CAUSE: ClassVar[str] = "Trello answered {status} to {operation} with a body that is not JSON."
    NOT_JSON_ACTION: ClassVar[str] = "Check the network and any proxy, then retry."
    REASON_CHARS_MAX: ClassVar[int] = 200
    PERMISSIONS: ClassVar[Tuple[str, ...]] = ("read", "write")
    MASK: ClassVar[str] = "********"

    def __init__(
        self,
        store: Optional[CredentialStore] = None,
        base_url: Optional[str] = None,
        retry_wait_s: Optional[float] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the client, with no I/O and no credential read.

        Args:
            store (Optional[CredentialStore]): The credential store, a default one when ``None``.
            base_url (Optional[str]): The address of the API, ``BASE_URL`` when ``None``.
            retry_wait_s (Optional[float]): The wait after a rate limit, ``RETRY_WAIT_S`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(base_url if base_url is not None else self.BASE_URL, store, retry_wait_s=retry_wait_s)
        self.key: Optional[str] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _secret(self, operation: str, name: CredentialName) -> str:
        """Read one secret from the store, and refuse one that cannot travel in a header or an address.

        Args:
            operation (str): The operation that needs it.
            name (CredentialName): The credential.

        Returns:
            str: The secret.

        Raises:
            SEProjectToolUnauthorizedError: If the secret holds a character that is not printable ASCII.
        """
        secret = super()._secret(operation, name)
        self.logger.debug("Checking the characters of the %s credential.", name.value)
        if not (secret.isascii() and secret.isprintable()):
            raise self._unsupported(
                SEProjectToolUnauthorizedError,
                operation,
                f"The {name.value} credential holds a line break, a control character or a non-ASCII character.",
                f"Run hscaffold credentials set {name.value} with a value that holds none.",
            )
        return secret

    def _wait_s(self, status: int, headers: Dict[str, str], raw: bytes, retries: int) -> Optional[float]:
        """Return the wait after a rate limit, longer at each retry when Trello names none.

        Args:
            status (int): The HTTP status.
            headers (Dict[str, str]): The headers of the answer, with lower-case names.
            raw (bytes): The body of the answer.
            retries (int): The number of retries already made.

        Returns:
            Optional[float]: The wait in seconds after a rate limit, ``None`` for any other answer.
        """
        return self._asked_wait_s(headers, self.retry_wait_s * (retries + 1)) if status == 429 else None

    def _credentials(self, operation: str) -> Tuple[str, str]:
        """Return the key and the token, read from the store at the first call only.

        Args:
            operation (str): The operation that needs them.

        Returns:
            Tuple[str, str]: The key, then the token.
        """
        self.logger.debug("Reading the credentials for %s if not cached.", operation)
        if self.key is None:
            self.key = self._secret(operation, self.KEY_CREDENTIAL)
        return self.key, self._token(operation)

    def _reason(self, raw: bytes, key: str, token: str) -> str:
        """Return the start of Trello's answer, without any secret.

        Args:
            raw (bytes): The body of the answer.
            key (str): The API key.
            token (str): The API token.

        Returns:
            str: At most ``REASON_CHARS_MAX`` characters, or a text that says there is no reason.
        """
        text = raw.decode("utf-8", errors="replace").strip()
        for secret in (key, token):
            text = text.replace(secret, self.MASK)
        text = text[: self.REASON_CHARS_MAX]
        self.logger.debug("Cut the answer to %d characters.", len(text))
        return text if text else "no reason given"

    ############################
    # Publicly Exposed Methods #
    ############################

    async def request(
        self,
        method: str,
        path: str,
        operation: str,
        params: Optional[Dict[str, str]] = None,
        refusal: Type[SEProjectToolError] = SEProjectToolRefusedError,
    ) -> JsonValue:
        """Send one authenticated call and return its parsed JSON answer.

        Args:
            method (str): GET, POST, PUT or DELETE.
            path (str): The path, starting with ``/``.
            operation (str): The operation, for the errors and the logs.
            params (Optional[Dict[str, str]]): The query string of a GET or a DELETE, the form body of a POST or
                a PUT.
            refusal (Type[SEProjectToolError]): The error for a refusal other than 401, 404 and 429.

        Returns:
            JsonValue: The JSON body of a 2xx answer, ``None`` for an empty body.

        Raises:
            SEProjectToolUnauthorizedError: If a credential is missing or refused.
            SEProjectToolError: The ``refusal`` class, for any other refusal.
        """
        key, token = self._credentials(operation)
        url = self.address + path
        encoded = urlencode(params) if params else ""
        data: Optional[bytes] = None
        headers = {
            "Authorization": f'OAuth oauth_consumer_key="{key}", oauth_token="{token}"',
            "Accept": "application/json",
        }
        if method in ("POST", "PUT"):
            data = encoded.encode("utf-8")
            headers["Content-Type"] = "application/x-www-form-urlencoded; charset=utf-8"
        elif encoded:
            url += "?" + encoded
        status, _, raw = await self._send_async(operation, method, url, headers, data)
        if 200 <= status < 300:
            self.logger.info("Trello %s done: %s %d.", operation, method, status)
            return self._decoded(operation, status, raw)
        if status == 401:
            raise self._unsupported(
                SEProjectToolUnauthorizedError,
                operation,
                f"Trello refused the credentials for {operation}.",
                f"Run hscaffold credentials set {self.KEY_CREDENTIAL.value} and hscaffold credentials set "
                f"{self.CREDENTIAL.value}.",
            )
        raise self._unsupported(
            SEProjectToolRefusedError if status == 404 else refusal,
            operation,
            f"Trello answered {status} to {operation}: {self._reason(raw, key, token)}.",
            "Check the board, the card and the token, then retry.",
        )

    async def permissions(self, operation: str) -> List[str]:
        """List the permissions the token grants.

        Args:
            operation (str): The operation, for the errors and the logs.

        Returns:
            List[str]: The sorted subset of ``PERMISSIONS`` that at least one permission grants.
        """
        _key, token = self._credentials(operation)
        quoted = quote(token, safe="")
        answer = await self.request("GET", f"/tokens/{quoted}", operation, params={"fields": "permissions"})
        granted: Set[str] = set()
        entries = answer.get("permissions") if isinstance(answer, dict) else None
        if isinstance(entries, list):
            for entry in entries:
                if isinstance(entry, dict):
                    granted.update(name for name in self.PERMISSIONS if entry.get(name) is True)
        self.logger.debug("The token grants %d permissions.", len(granted))
        return sorted(granted)

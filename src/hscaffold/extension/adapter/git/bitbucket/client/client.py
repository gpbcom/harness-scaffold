from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.http.git import GitHostClient
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.git.exception import SEGitHostNotFoundError


class BitbucketApi(GitHostClient):
    """Make calls to the Bitbucket Cloud REST API 2.0 with the standard library, using the store's token.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter, as the errors name it.
        SERVICE (ClassVar[str]): The name of the host, as a person reads it.
        CREDENTIAL (ClassVar[CredentialName]): The credential the token is read from.
        SITE (ClassVar[str]): The address of the Bitbucket Cloud API.
        RETRIES_MAX (ClassVar[int]): The default number of times a call is sent again.
        DENIED_STATUSES (ClassVar[Tuple[int, ...]]): The statuses that refuse the token.
        UNREACHABLE_CAUSE (ClassVar[str]): The cause of a request with no answer.
        RATE_CAUSE (ClassVar[str]): The cause of a rate limit that outlasts the retries.
        repository (Optional[str]): The repository, ``<workspace>/<repository-slug>``.
        logger (Logger): Logger of the class.

    Notes:
        - **The token is read only from the store, and is never logged, quoted in an error or returned.**
    """

    ADAPTER_ID: ClassVar[str] = "bitbucket"
    SERVICE: ClassVar[str] = "Bitbucket"
    CREDENTIAL: ClassVar[CredentialName] = CredentialName.BITBUCKET
    SITE: ClassVar[str] = "https://api.bitbucket.org/2.0"
    RETRIES_MAX: ClassVar[int] = 2
    DENIED_STATUSES: ClassVar[Tuple[int, ...]] = (401, 403)
    UNREACHABLE_CAUSE: ClassVar[str] = "Cannot reach Bitbucket: {problem}."
    RATE_CAUSE: ClassVar[str] = "Bitbucket still rate-limits the calls after {requests} tries."

    def __init__(
        self,
        repository: Optional[str] = None,
        site: Optional[str] = None,
        store: Optional[CredentialStore] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create one client.

        Args:
            repository (Optional[str]): The repository, ``<workspace>/<repository-slug>``.
            site (Optional[str]): The API address, ``SITE`` when ``None``.
            store (Optional[CredentialStore]): The credential store, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        address = site if site else self.SITE
        super().__init__(address, address, store)
        self.repository = repository
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _detail(self, body: JsonValue, status: int) -> str:
        """Return the message Bitbucket gives for a refusal.

        Args:
            body (JsonValue): The parsed body, ``None`` when it is not JSON.
            status (int): The HTTP status.

        Returns:
            str: The message without its full stop, or an empty text.
        """
        self.logger.debug("Reading the reason of status %d.", status)
        detail = body.get("error") if isinstance(body, dict) else None
        message = detail.get("message") if isinstance(detail, dict) else None
        return message.strip().rstrip(".") if isinstance(message, str) else ""

    ############################
    # Publicly Exposed Methods #
    ############################

    def repository_path(self, operation: str, suffix: str) -> str:
        """Build the path of the repository, and of a resource below it.

        Args:
            operation (str): The operation that asks.
            suffix (str): The path below the repository, empty for the repository itself.

        Returns:
            str: ``/repositories/<workspace>/<slug>``, then ``/`` and the suffix when there is one.

        Raises:
            SEGitHostNotFoundError: If the repository is not ``<workspace>/<slug>``.
        """
        parts = self.repository.split("/") if self.repository else []
        if len(parts) != 2 or not parts[0].strip() or not parts[1].strip():
            raise self._unsupported(
                SEGitHostNotFoundError,
                operation,
                "The repository is not set as <workspace>/<repository-slug>.",
                "Set git.repository to <workspace>/<repository-slug>.",
            )
        path = f"/repositories/{parts[0].strip()}/{parts[1].strip()}"
        self.logger.debug("Built the repository path for %s.", operation)
        return f"{path}/{suffix}" if suffix else path

    async def pages(self, operation: str, path: str, query: Optional[Dict[str, str]] = None) -> List[JsonValue]:
        """Read a list, following the ``next`` address of each page.

        Args:
            operation (str): The operation that calls.
            path (str): The path below the site.
            query (Optional[Dict[str, str]]): The query parameters of the first page, if any.

        Returns:
            List[JsonValue]: The ``values`` of every page, in order.
        """
        values: List[JsonValue] = []
        url: Optional[str] = self._url(path, query)
        while url:
            page, _ = await self._call(operation, "GET", url)
            url = None
            if isinstance(page, dict):
                found = page.get("values")
                if isinstance(found, list):
                    values.extend(found)
                following = page.get("next")
                url = self._next_url(operation, following if isinstance(following, str) and following else None)
        self.logger.debug("Read %d values for %s.", len(values), operation)
        return values

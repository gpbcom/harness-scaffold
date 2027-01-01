from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from typing import AsyncIterator, ClassVar, Dict, List, Optional, Tuple, Type
from urllib.parse import quote

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.http.pm import ProjectToolClient
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)
from hscaffold.model.extension.adapter.pm.notion.database.database import NotionDatabase
from hscaffold.model.extension.adapter.pm.notion.page.page import NotionPage
from hscaffold.model.extension.adapter.pm.notion.paragraph.paragraph import NotionParagraph
from hscaffold.model.extension.adapter.pm.notion.property.enums import NotionPropertyKind
from hscaffold.model.extension.adapter.pm.notion.property.property import NotionProperty
from hscaffold.model.extension.adapter.pm.notion.user.user import NotionUser


class NotionClient(ProjectToolClient):
    """Sends calls to the Notion API with the token of the credential store.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter, named by every error.
        SERVICE (ClassVar[str]): The name of the tool, as a person reads it.
        CREDENTIAL (ClassVar[CredentialName]): The credential holding the token.
        API_URL (ClassVar[str]): The address of the Notion API.
        API_VERSION (ClassVar[str]): The version of the Notion API sent in every call.
        CREDENTIAL_ACTION (ClassVar[str]): The sentence that says how to store the token.
        UNREACHABLE_CAUSE (ClassVar[str]): The cause of a request with no answer.
        UNREACHABLE_ACTION (ClassVar[str]): What a person does about a request with no answer.
        RATE_CAUSE (ClassVar[str]): The cause of a rate limit that outlasts the retries.
        RATE_ACTION (ClassVar[str]): What a person does about a rate limit.
        logger (Logger): Logger of the client.

    Notes:
        - **The token is read at each call and never kept: no field, error or log line holds it.**
    """

    ADAPTER_ID: ClassVar[str] = "notion"
    SERVICE: ClassVar[str] = "Notion"
    CREDENTIAL: ClassVar[CredentialName] = CredentialName.NOTION
    API_URL: ClassVar[str] = "https://api.notion.com"
    API_VERSION: ClassVar[str] = "2022-06-28"
    CREDENTIAL_ACTION: ClassVar[str] = "Store the notion token with hscaffold credentials set {credential}."
    UNREACHABLE_CAUSE: ClassVar[str] = "Notion cannot be reached ({problem})."
    UNREACHABLE_ACTION: ClassVar[str] = "Check the network and the status of Notion, then run it again."
    RATE_CAUSE: ClassVar[str] = "Notion still answered 429 after the retries."
    RATE_ACTION: ClassVar[str] = "Wait a few minutes, then run the command again."

    def __init__(
        self,
        api_url: Optional[str] = None,
        credentials: Optional[CredentialStore] = None,
        timeout_s: Optional[float] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the client.

        Args:
            api_url (Optional[str]): The address of the API, ``API_URL`` when ``None``.
            credentials (Optional[CredentialStore]): The store of the token, a default one when ``None``.
            timeout_s (Optional[float]): The timeout of one call in seconds, ``TIMEOUT_S`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(api_url if api_url else self.API_URL, credentials, timeout_s)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _token(self, operation: str) -> str:
        """Return the token, read from the store at each call so that no field holds it.

        Args:
            operation (str): The operation that needs it.

        Returns:
            str: The token.
        """
        return self._secret(operation, self.CREDENTIAL)

    def _wait_s(self, status: int, headers: Dict[str, str], raw: bytes, retries: int) -> Optional[float]:
        """Return the wait after a rate limit or a failure of Notion itself.

        Args:
            status (int): The HTTP status.
            headers (Dict[str, str]): The headers of the answer, with lower-case names.
            raw (bytes): The body of the answer.
            retries (int): The number of retries already made.

        Returns:
            Optional[float]: The wait in seconds after a 429 or a 5xx, ``None`` for any other answer.
        """
        return self._asked_wait_s(headers, self.retry_wait_s) if status == 429 or status >= 500 else None

    def _exhausted(self, operation: str, status: int, retries: int) -> Tuple[Type[SEProjectToolError], str, str]:
        """Say which error ends a call that every retry left without an answer.

        Args:
            operation (str): The operation that failed.
            status (int): The HTTP status of the last answer.
            retries (int): The number of retries made.

        Returns:
            Tuple[Type[SEProjectToolError], str, str]: Unreachable after a 5xx, and rate-limited after a 429.
        """
        if status == 429:
            self.logger.debug("Notion still rate-limits %s.", operation)
            return super()._exhausted(operation, status, retries)
        cause = f"Notion still answered {status} after the retries."
        return SEProjectToolUnreachableError, cause, self.UNREACHABLE_ACTION

    def _objects(self, value: JsonValue) -> List[Dict[str, JsonValue]]:
        """Return the objects of a JSON list.

        Args:
            value (JsonValue): The JSON value.

        Returns:
            List[Dict[str, JsonValue]]: The objects, empty when the value is not a list.
        """
        if not isinstance(value, list):
            self.logger.debug("The value is not a list.")
            return []
        return [entry for entry in value if isinstance(entry, dict)]

    def _string(self, answer: Dict[str, JsonValue], key: str) -> Optional[str]:
        """Return a non-blank string of an answer.

        Args:
            answer (Dict[str, JsonValue]): The JSON object.
            key (str): The key of the string.

        Returns:
            Optional[str]: The string, ``None`` when it is missing or blank.
        """
        value = answer.get(key)
        self.logger.debug("Read the key %s of an answer.", key)
        return value if isinstance(value, str) and value.strip() else None

    def _named_values(self, value: JsonValue) -> List[JsonEntry]:
        """Return the entries of a ``properties`` object that have a name.

        Args:
            value (JsonValue): The ``properties`` of an answer.

        Returns:
            List[JsonEntry]: The entries with a non-blank name, empty when the value is no object.
        """
        if not isinstance(value, dict):
            self.logger.debug("The answer has no properties.")
            return []
        return [JsonEntry(key=name, value=entry) for name, entry in value.items() if name.strip()]

    def _plain_text(self, rich_text: JsonValue) -> str:
        """Join the plain text of a rich text list.

        Args:
            rich_text (JsonValue): The rich text list.

        Returns:
            str: The joined plain text, empty when there is none.
        """
        parts = [part.get("plain_text") for part in self._objects(rich_text)]
        self.logger.debug("The rich text has %d parts.", len(parts))
        return "".join(text for text in parts if isinstance(text, str))

    def _database_of(self, answer: Dict[str, JsonValue]) -> NotionDatabase:
        """Read an answer as a database.

        Args:
            answer (Dict[str, JsonValue]): The JSON of the database.

        Returns:
            NotionDatabase: The database, with empty values for what is missing.
        """
        database = NotionDatabase(
            id=self._string(answer, "id"),
            name=self._plain_text(answer.get("title")),
            url=self._string(answer, "url"),
            properties=self._named_values(answer.get("properties")),
        )
        self.logger.debug("Read the database %s.", database.id)
        return database

    def _page_of(self, answer: Dict[str, JsonValue]) -> NotionPage:
        """Read an answer as a page.

        Args:
            answer (Dict[str, JsonValue]): The JSON of the page.

        Returns:
            NotionPage: The page, with empty values for what is missing.
        """
        page = NotionPage(
            id=self._string(answer, "id"),
            url=self._string(answer, "url"),
            archived=answer.get("archived") is True,
            properties=self._named_values(answer.get("properties")),
        )
        self.logger.debug("Read the page %s.", page.id)
        return page

    def _user_of(self, answer: Dict[str, JsonValue]) -> Optional[NotionUser]:
        """Read an answer as a user.

        Args:
            answer (Dict[str, JsonValue]): The JSON of the user.

        Returns:
            Optional[NotionUser]: The user, ``None`` when the answer has no id.
        """
        account_id = self._string(answer, "id")
        if account_id is None:
            self.logger.debug("The user has no id.")
            return None
        name = answer.get("name")
        person = answer.get("person")
        return NotionUser(
            id=account_id,
            name=name if isinstance(name, str) else None,
            email=self._string(person, "email") if isinstance(person, dict) else None,
            person=answer.get("type") == "person",
        )

    def _value_of(self, entry: NotionProperty) -> Dict[str, JsonValue]:
        """Write the value of a property as Notion reads it.

        Args:
            entry (NotionProperty): The property.

        Returns:
            Dict[str, JsonValue]: The value under the type of the property.
        """
        self.logger.debug("Writing the %s property %s.", entry.kind.value, entry.name)
        match entry.kind:
            case NotionPropertyKind.TITLE:
                return {"title": [{"type": "text", "text": {"content": entry.values[0]}}]}
            case NotionPropertyKind.STATUS:
                return {"status": {"name": entry.values[0]}}
            case NotionPropertyKind.SELECT:
                return {"select": {"name": entry.values[0]}}
            case NotionPropertyKind.PEOPLE:
                return {"people": [{"object": "user", "id": account_id} for account_id in entry.values]}
            case NotionPropertyKind.RELATION:
                return {"relation": [{"id": page_id} for page_id in entry.values]}
            case NotionPropertyKind.MULTI_SELECT:
                return {"multi_select": [{"name": name} for name in entry.values]}

    def _properties_of(self, properties: List[NotionProperty]) -> Dict[str, JsonValue]:
        """Write the ``properties`` body of a page, the last value of a name winning.

        Args:
            properties (List[NotionProperty]): The properties to set.

        Returns:
            Dict[str, JsonValue]: The values keyed by property name.
        """
        self.logger.debug("Writing %d properties.", len(properties))
        return {entry.name: self._value_of(entry) for entry in properties}

    def _block_of(self, paragraph: NotionParagraph) -> Dict[str, JsonValue]:
        """Write a paragraph block.

        Args:
            paragraph (NotionParagraph): The paragraph.

        Returns:
            Dict[str, JsonValue]: The block, one text per chunk.
        """
        rich_text: List[JsonValue] = [{"type": "text", "text": {"content": chunk}} for chunk in paragraph.chunks]
        self.logger.debug("Writing a paragraph of %d chunks.", len(rich_text))
        return {"object": "block", "type": "paragraph", "paragraph": {"rich_text": rich_text}}

    async def _request(
        self, operation: str, method: str, path: str, body: Optional[Dict[str, JsonValue]] = None
    ) -> Dict[str, JsonValue]:
        """Send one call to Notion, waiting and retrying after a 429 or a 5xx answer.

        Args:
            operation (str): The operation, named by every error.
            method (str): The HTTP method.
            path (str): The path, starting with ``/v1/``.
            body (Optional[Dict[str, JsonValue]]): The JSON body, when there is one.

        Returns:
            Dict[str, JsonValue]: The decoded JSON object of the answer.

        Raises:
            SEProjectToolUnauthorizedError: If the token is missing or Notion answers 401 or 403.
            SEProjectToolRefusedError: If Notion answers another 4xx but 429.
            SEProjectToolUnreachableError: If the answer is not a JSON object.
        """
        headers = {
            "Authorization": f"Bearer {self._token(operation)}",
            "Notion-Version": self.API_VERSION,
            "Content-Type": "application/json",
        }
        data = json.dumps(body).encode("utf-8") if body is not None else None
        self.logger.debug("Notion %s %s for %s.", method, path, operation)
        status, _, raw = await self._send_async(operation, method, self.address + path, headers, data)
        answer = self._loaded(raw)
        if status in (401, 403):
            raise self._unsupported(
                SEProjectToolUnauthorizedError,
                operation,
                f"Notion refused the notion credential with status {status}.",
                self._text(self.CREDENTIAL_ACTION, operation),
            )
        if not 200 <= status < 300:
            found = answer.get("message") if isinstance(answer, dict) else None
            message = found.strip() if isinstance(found, str) else ""
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                f"Notion refused the call with status {status}" + (f": {message}" if message else "."),
                "Fix the request or the Notion setup, then run it again.",
            )
        if not isinstance(answer, dict):
            raise self._unsupported(
                SEProjectToolUnreachableError,
                operation,
                "Notion answered with a body that is not a JSON object.",
                self.UNREACHABLE_ACTION,
            )
        return answer

    ############################
    # Publicly Exposed Methods #
    ############################

    async def database(self, operation: str, database_id: str) -> NotionDatabase:
        """Read a database.

        Args:
            operation (str): The operation, named by every error.
            database_id (str): The id of the database.

        Returns:
            NotionDatabase: The database.
        """
        return self._database_of(await self._request(operation, "GET", f"/v1/databases/{quote(database_id, safe='')}"))

    async def query(
        self, operation: str, database_id: str, criteria: Optional[Dict[str, JsonValue]] = None
    ) -> List[NotionPage]:
        """Query a database, following the cursor of every page of results.

        Args:
            operation (str): The operation, named by every error.
            database_id (str): The id of the database.
            criteria (Optional[Dict[str, JsonValue]]): The ``filter`` of the query, none for every page.

        Returns:
            List[NotionPage]: The pages in order.
        """
        path = f"/v1/databases/{quote(database_id, safe='')}/query"
        pages: List[NotionPage] = []
        cursor: Optional[str] = None
        while True:
            body: Dict[str, JsonValue] = {}
            if criteria is not None:
                body["filter"] = criteria
            if cursor is not None:
                body["start_cursor"] = cursor
            answer = await self._request(operation, "POST", path, body)
            pages.extend(self._page_of(entry) for entry in self._objects(answer.get("results")))
            cursor = self._string(answer, "next_cursor")
            if answer.get("has_more") is not True or cursor is None:
                break
        self.logger.debug("The query of %s found %d pages.", operation, len(pages))
        return pages

    async def page(self, operation: str, page_id: str) -> NotionPage:
        """Read a page.

        Args:
            operation (str): The operation, named by every error.
            page_id (str): The id of the page.

        Returns:
            NotionPage: The page.
        """
        return self._page_of(await self._request(operation, "GET", f"/v1/pages/{page_id}"))

    async def create_page(
        self,
        operation: str,
        database_id: str,
        properties: List[NotionProperty],
        paragraphs: List[NotionParagraph],
    ) -> NotionPage:
        """Create a page in a database.

        Args:
            operation (str): The operation, named by every error.
            database_id (str): The id of the database.
            properties (List[NotionProperty]): The properties of the page.
            paragraphs (List[NotionParagraph]): The body of the page.

        Returns:
            NotionPage: The created page.
        """
        body: Dict[str, JsonValue] = {
            "parent": {"database_id": database_id},
            "properties": self._properties_of(properties),
            "children": [self._block_of(paragraph) for paragraph in paragraphs],
        }
        self.logger.debug("Creating a page for %s.", operation)
        return self._page_of(await self._request(operation, "POST", "/v1/pages", body))

    async def update_page(self, operation: str, page_id: str, properties: List[NotionProperty]) -> NotionPage:
        """Set properties of a page.

        Args:
            operation (str): The operation, named by every error.
            page_id (str): The id of the page.
            properties (List[NotionProperty]): The properties to set.

        Returns:
            NotionPage: The page after the change.
        """
        body: Dict[str, JsonValue] = {"properties": self._properties_of(properties)}
        self.logger.debug("Updating the page %s for %s.", page_id, operation)
        return self._page_of(await self._request(operation, "PATCH", f"/v1/pages/{page_id}", body))

    async def set_options(self, operation: str, database_id: str, property_name: str, options: List[str]) -> None:
        """Set the options of a multi-select property of a database.

        Args:
            operation (str): The operation, named by every error.
            database_id (str): The id of the database.
            property_name (str): The name of the property.
            options (List[str]): The names of every option.
        """
        named: List[JsonValue] = [{"name": name} for name in options]
        body: Dict[str, JsonValue] = {"properties": {property_name: {"multi_select": {"options": named}}}}
        await self._request(operation, "PATCH", f"/v1/databases/{database_id}", body)
        self.logger.debug("Set %d options of the property %s.", len(named), property_name)

    async def add_relations(self, operation: str, database_id: str, names: List[str]) -> None:
        """Add relation properties from a database to itself.

        Args:
            operation (str): The operation, named by every error.
            database_id (str): The id of the database.
            names (List[str]): The names of the properties.
        """
        schema: Dict[str, JsonValue] = {
            name: {"relation": {"database_id": database_id, "single_property": {}}} for name in names
        }
        await self._request(operation, "PATCH", f"/v1/databases/{database_id}", {"properties": schema})
        self.logger.debug("Added the relations %s.", names)

    async def bot(self, operation: str) -> Optional[NotionUser]:
        """Read the bot user of the token.

        Args:
            operation (str): The operation, named by every error.

        Returns:
            Optional[NotionUser]: The bot, ``None`` when the answer has no id.
        """
        return self._user_of(await self._request(operation, "GET", "/v1/users/me"))

    async def users(self, operation: str) -> AsyncIterator[NotionUser]:
        """List the users, asking for a page of results only when it is needed.

        Args:
            operation (str): The operation, named by every error.

        Yields:
            NotionUser: Each user that has an id.
        """
        path = "/v1/users"
        while True:
            answer = await self._request(operation, "GET", path)
            for entry in self._objects(answer.get("results")):
                user = self._user_of(entry)
                if user is not None:
                    yield user
            cursor = self._string(answer, "next_cursor")
            if answer.get("has_more") is not True or cursor is None:
                break
            path = f"/v1/users?start_cursor={cursor}"
        self.logger.debug("Listed every user for %s.", operation)

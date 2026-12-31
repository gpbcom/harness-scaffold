from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Set, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.trello.client.client import TrelloApi
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolRefusedError
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from hscaffold.model.extension.adapter.pm.tool.column.column import ToolColumn
from hscaffold.model.extension.adapter.pm.tool.label.label import ToolLabel


class TrelloReader:
    """The board named by ``project-management.project``, and the block the engine keeps in its cards' descriptions.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter, carried by every error.
        SEPARATOR (ClassVar[str]): The line that starts the block.
        KIND_KEY (ClassVar[str]): The key of the item's kind.
        PARENT_KEY (ClassVar[str]): The key of the parent links.
        BLOCKED_BY_KEY (ClassVar[str]): The key of the blocked-by links.
        FINGERPRINT_KEY (ClassVar[str]): The key of a filed issue's fingerprint.
        ISSUE_KIND_KEY (ClassVar[str]): The key of a filed issue's kind.
        api (TrelloApi): The client that sends the calls.
        name (str): The name of the board, empty when none is set.
        board_id (Optional[str]): The id of the board, ``None`` until it is found.
        url (Optional[str]): The address of the board, ``None`` until it is found.
        logger (Logger): The logger of the class.

    Notes:
        - **It never creates a list: the lists are the person's.**
        - The block is ``<body>``, a blank line, the separator, then one ``<key>: <value>`` line per value.
        - Keys are sorted by name, and the values of a key keep their order.
        - Reading and writing a description makes no call and needs no board.
    """

    ADAPTER_ID: ClassVar[str] = "trello"
    SEPARATOR: ClassVar[str] = "--- hscaffold ---"
    KIND_KEY: ClassVar[str] = "hscaffold-kind"
    PARENT_KEY: ClassVar[str] = "hscaffold-parent"
    BLOCKED_BY_KEY: ClassVar[str] = "hscaffold-blocked-by"
    FINGERPRINT_KEY: ClassVar[str] = "hscaffold-fingerprint"
    ISSUE_KIND_KEY: ClassVar[str] = "hscaffold-issue-kind"

    def __init__(self, api: TrelloApi, name: str, logger: Optional[Logger] = None) -> None:
        """Create the reader of one board, with no call.

        Args:
            api (TrelloApi): The client that sends the calls.
            name (str): The name of the board, empty when none is set.
            logger (Optional[Logger]): The logger to use.
        """
        self.api = api
        self.name = name
        self.board_id: Optional[str] = None
        self.url: Optional[str] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _text(self, entry: JsonValue, key: str) -> Optional[str]:
        """Read one string field of a JSON object.

        Args:
            entry (JsonValue): The JSON value, an object when well formed.
            key (str): The field to read.

        Returns:
            Optional[str]: The field, or ``None`` when it is absent or not a string.
        """
        value = entry.get(key) if isinstance(entry, dict) else None
        self.logger.debug("Read field %s as %s.", key, type(value).__name__)
        return value if isinstance(value, str) else None

    def _entries(self, answer: JsonValue) -> List[JsonValue]:
        """Return the entries of a JSON list answer.

        Args:
            answer (JsonValue): The parsed answer.

        Returns:
            List[JsonValue]: The entries, empty when the answer is not a list.
        """
        return list(answer) if isinstance(answer, list) else []

    def _cache(self, answer: JsonValue) -> Optional[ProjectBoard]:
        """Turn a board object into a ``ProjectBoard`` and cache it.

        Args:
            answer (JsonValue): One board of Trello's answer.

        Returns:
            Optional[ProjectBoard]: The board, or ``None`` when the answer holds no id.
        """
        tool_id = self._text(answer, "id")
        if tool_id is None:
            self.logger.debug("An answer for board %s holds no id.", self.name)
            return None
        self.board_id = tool_id
        self.url = self._text(answer, "url")
        self.logger.debug("Cached board %s as %s.", self.name, tool_id)
        return ProjectBoard(tool_id=tool_id, name=self.name, url=self.url)

    def _split(self, text: str) -> Tuple[str, List[Tuple[str, str]]]:
        """Split a text into its body and the pairs of its block.

        Args:
            text (str): The card's description.

        Returns:
            Tuple[str, List[Tuple[str, str]]]: The body and the ``(key, value)`` pairs in order.
        """
        lines = text.split("\n")
        index = -1
        for position, line in enumerate(lines):
            if line.strip() == self.SEPARATOR:
                index = position
        if index < 0:
            self.logger.debug("No separator in a text of %d lines.", len(lines))
            return text.rstrip(), []
        pairs: List[Tuple[str, str]] = []
        for line in lines[index + 1 :]:
            key, colon, value = line.partition(":")
            if colon and key.strip() and value.strip():
                pairs.append((key.strip(), value.strip()))
        self.logger.debug("Found %d pairs after line %d.", len(pairs), index)
        return "\n".join(lines[:index]).rstrip(), pairs

    def _render(self, body: str, pairs: List[Tuple[str, str]]) -> str:
        """Write a body and pairs as a text.

        Args:
            body (str): The body.
            pairs (List[Tuple[str, str]]): The ``(key, value)`` pairs.

        Returns:
            str: The text, the body alone when there is no pair.
        """
        if not pairs:
            return body
        ordered = sorted(pairs, key=lambda pair: pair[0])
        block = "\n".join(f"{key}: {value}" for key, value in ordered)
        self.logger.debug("Rendering %d pairs.", len(ordered))
        if not body:
            return f"{self.SEPARATOR}\n{block}"
        return f"{body}\n\n{self.SEPARATOR}\n{block}"

    ############################
    # Publicly Exposed Methods #
    ############################

    def body_of(self, text: str) -> str:
        """Return the text before the separator.

        Args:
            text (str): The card's description.

        Returns:
            str: The body, trailing whitespace stripped.
        """
        return self._split(text)[0]

    def values_of(self, text: str, key: str) -> List[str]:
        """Return the values of a key in the block.

        Args:
            text (str): The card's description.
            key (str): The key to read.

        Returns:
            List[str]: The values in order, empty when the key is absent.
        """
        values = [value for name, value in self._split(text)[1] if name == key]
        self.logger.debug("Read %d values of %s.", len(values), key)
        return values

    def with_body(self, text: str, body: str) -> str:
        """Replace the body of a text and keep its block.

        Args:
            text (str): The card's description.
            body (str): The new body.

        Returns:
            str: The new text.
        """
        pairs = self._split(text)[1]
        self.logger.debug("Replacing the body, keeping %d pairs.", len(pairs))
        return self._render(body.rstrip(), pairs)

    def with_values(self, text: str, key: str, values: List[str]) -> str:
        """Replace every line of a key by one line per value.

        Args:
            text (str): The card's description.
            key (str): The key to write.
            values (List[str]): The values, duplicates dropped with the first kept.

        Returns:
            str: The new text, with the key removed when there is no value.
        """
        body, pairs = self._split(text)
        kept = [pair for pair in pairs if pair[0] != key]
        kept.extend((key, value) for value in dict.fromkeys(values))
        self.logger.debug("Writing %d values of %s.", len(values), key)
        return self._render(body, kept)

    async def find_board(self, operation: str) -> Optional[ProjectBoard]:
        """Find the board named, from the cache when it is known.

        Args:
            operation (str): The operation, for the errors and the logs.

        Returns:
            Optional[ProjectBoard]: The board, or ``None`` when no board has the name.
        """
        if self.board_id is not None:
            self.logger.debug("Board %s is cached.", self.name)
            return ProjectBoard(tool_id=self.board_id, name=self.name, url=self.url)
        answer = await self.api.request(
            "GET", "/members/me/boards", operation, params={"filter": "open", "fields": "name,url"}
        )
        for entry in self._entries(answer):
            if self._text(entry, "name") == self.name:
                board = self._cache(entry)
                if board is not None:
                    self.logger.info("Found the Trello board %s.", self.name)
                    return board
        self.logger.debug("No Trello board is named %s.", self.name)
        return None

    async def ensure_board(self, operation: str) -> ProjectBoard:
        """Find the board, or create it without any list.

        Args:
            operation (str): The operation, for the errors and the logs.

        Returns:
            ProjectBoard: The board found or created.

        Raises:
            SEProjectToolRefusedError: If Trello's answer to the creation holds no board id.
        """
        found = await self.find_board(operation)
        if found is not None:
            return found
        answer = await self.api.request(
            "POST", "/boards", operation, params={"name": self.name, "defaultLists": "false"}
        )
        created = self._cache(answer)
        if created is None:
            self.logger.error("Trello answered no board id when creating %s.", self.name)
            raise SEProjectToolRefusedError(
                self.ADAPTER_ID,
                operation,
                f"Trello answered no id for the new board {self.name}.",
                "Retry, or create the board by hand.",
            )
        self.logger.info("Created the Trello board %s.", self.name)
        return created

    async def require_board(self, operation: str) -> str:
        """Return the id of the board, which must exist.

        Args:
            operation (str): The operation, for the errors and the logs.

        Returns:
            str: The board id.

        Raises:
            SEProjectToolRefusedError: If no board has the name.
        """
        found = await self.find_board(operation)
        if found is None:
            self.logger.error("No Trello board is named %s for %s.", self.name, operation)
            raise SEProjectToolRefusedError(
                self.ADAPTER_ID,
                operation,
                f"No Trello board is named {self.name}.",
                "Create the board first, then retry.",
            )
        return found.tool_id

    async def lists(self, operation: str) -> List[ToolColumn]:
        """Read the open lists of the board.

        Args:
            operation (str): The operation, for the errors and the logs.

        Returns:
            List[ToolColumn]: The open lists in the board's order, the first of each name, incomplete entries left out.
        """
        board_id = await self.require_board(operation)
        answer = await self.api.request(
            "GET", f"/boards/{board_id}/lists", operation, params={"filter": "open", "fields": "name"}
        )
        result: List[ToolColumn] = []
        seen: Set[str] = set()
        for entry in self._entries(answer):
            name = (self._text(entry, "name") or "").strip()
            list_id = (self._text(entry, "id") or "").strip()
            if name and list_id and name not in seen:
                seen.add(name)
                result.append(ToolColumn(id=list_id, name=name))
        self.logger.debug("Read %d open lists of %s.", len(result), self.name)
        return result

    async def labels(self, operation: str) -> List[ToolLabel]:
        """Read the named labels of the board.

        Args:
            operation (str): The operation, for the errors and the logs.

        Returns:
            List[ToolLabel]: The named labels, the first of each name.
        """
        board_id = await self.require_board(operation)
        answer = await self.api.request("GET", f"/boards/{board_id}/labels", operation, params={"fields": "name,color"})
        result: List[ToolLabel] = []
        seen: Set[str] = set()
        for entry in self._entries(answer):
            name = (self._text(entry, "name") or "").strip()
            label_id = (self._text(entry, "id") or "").strip()
            if name and label_id and name not in seen:
                seen.add(name)
                result.append(ToolLabel(id=label_id, name=name))
        self.logger.debug("Read %d labels of %s.", len(result), self.name)
        return result

    async def label_ids(self, names: List[str], operation: str) -> List[str]:
        """Return the ids of the labels named, creating each missing one once.

        Args:
            names (List[str]): The label names.
            operation (str): The operation, for the errors and the logs.

        Returns:
            List[str]: The label ids, in the order of ``names``.

        Raises:
            SEProjectToolRefusedError: If Trello's answer to a creation holds no label id.
        """
        if not names:
            self.logger.debug("No label asked for %s.", operation)
            return []
        known = {label.name: label.id for label in await self.labels(operation)}
        board_id = await self.require_board(operation)
        ids: List[str] = []
        for name in names:
            key = name.strip()
            if key not in known:
                answer = await self.api.request(
                    "POST", f"/boards/{board_id}/labels", operation, params={"name": name, "color": "null"}
                )
                created = self._text(answer, "id")
                if created is None:
                    self.logger.error("Trello answered no id when creating the label %s.", name)
                    raise SEProjectToolRefusedError(
                        self.ADAPTER_ID,
                        operation,
                        f"Trello answered no id for the new label {name}.",
                        "Retry, or create the label by hand.",
                    )
                known[key] = created
                self.logger.info("Created the Trello label %s.", name)
            ids.append(known[key])
        return ids

    async def members(self, operation: str) -> List[ToolAccount]:
        """Read the members of the board.

        Args:
            operation (str): The operation, for the errors and the logs.

        Returns:
            List[ToolAccount]: The members, in Trello's order.
        """
        board_id = await self.require_board(operation)
        answer = await self.api.request(
            "GET", f"/boards/{board_id}/members", operation, params={"fields": "fullName,username"}
        )
        result: List[ToolAccount] = []
        for entry in self._entries(answer):
            member_id = self._text(entry, "id")
            full_name = self._text(entry, "fullName")
            username = self._text(entry, "username")
            if member_id is None:
                continue
            result.append(ToolAccount(id=member_id, display_name=full_name or username or member_id, handle=username))
        self.logger.debug("Read %d members of %s.", len(result), self.name)
        return result

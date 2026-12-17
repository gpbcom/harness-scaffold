from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.trello.client.client import TrelloApi
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolRefusedError
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class TrelloBoard:
    """The board named by ``project-management.project``, with its lists, labels and members.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter, carried by every error.
        api (TrelloApi): The client that sends the calls.
        name (str): The name of the board.
        board_id (Optional[str]): The id of the board, ``None`` until it is found.
        url (Optional[str]): The address of the board, ``None`` until it is found.
        logger (Logger): The logger of the class.

    Notes:
        - **The board never creates a list: the lists are the person's.**
    """

    ADAPTER_ID: ClassVar[str] = "trello"

    def __init__(self, api: TrelloApi, name: str, logger: Optional[Logger] = None) -> None:
        """Create the board, with no call.

        Args:
            api (TrelloApi): The client that sends the calls.
            name (str): The name of the board.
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

    ############################
    # Publicly Exposed Methods #
    ############################

    def find(self, operation: str) -> Optional[ProjectBoard]:
        """Find the board named, from the cache when it is known.

        Args:
            operation (str): The operation, for the errors and the logs.

        Returns:
            Optional[ProjectBoard]: The board, or ``None`` when no board has the name.
        """
        if self.board_id is not None:
            self.logger.debug("Board %s is cached.", self.name)
            return ProjectBoard(tool_id=self.board_id, name=self.name, url=self.url)
        answer = self.api.request(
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

    def ensure(self, operation: str) -> ProjectBoard:
        """Find the board, or create it without any list.

        Args:
            operation (str): The operation, for the errors and the logs.

        Returns:
            ProjectBoard: The board found or created.

        Raises:
            SEProjectToolRefusedError: If Trello's answer to the creation holds no board id.
        """
        found = self.find(operation)
        if found is not None:
            return found
        answer = self.api.request("POST", "/boards", operation, params={"name": self.name, "defaultLists": "false"})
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

    def require(self, operation: str) -> str:
        """Return the id of the board, which must exist.

        Args:
            operation (str): The operation, for the errors and the logs.

        Returns:
            str: The board id.

        Raises:
            SEProjectToolRefusedError: If no board has the name.
        """
        found = self.find(operation)
        if found is None:
            self.logger.error("No Trello board is named %s for %s.", self.name, operation)
            raise SEProjectToolRefusedError(
                self.ADAPTER_ID,
                operation,
                f"No Trello board is named {self.name}.",
                "Create the board first, then retry.",
            )
        return found.tool_id

    def lists(self, operation: str) -> Dict[str, str]:
        """Read the open lists of the board.

        Args:
            operation (str): The operation, for the errors and the logs.

        Returns:
            Dict[str, str]: The list id of each open list name, in the board's order.
        """
        board_id = self.require(operation)
        answer = self.api.request(
            "GET", f"/boards/{board_id}/lists", operation, params={"filter": "open", "fields": "name"}
        )
        result: Dict[str, str] = {}
        for entry in self._entries(answer):
            name = self._text(entry, "name")
            list_id = self._text(entry, "id")
            if name is not None and list_id is not None and name not in result:
                result[name] = list_id
        self.logger.debug("Read %d open lists of %s.", len(result), self.name)
        return result

    def labels(self, operation: str) -> Dict[str, str]:
        """Read the named labels of the board.

        Args:
            operation (str): The operation, for the errors and the logs.

        Returns:
            Dict[str, str]: The id of each label name, unnamed labels left out.
        """
        board_id = self.require(operation)
        answer = self.api.request("GET", f"/boards/{board_id}/labels", operation, params={"fields": "name,color"})
        result: Dict[str, str] = {}
        for entry in self._entries(answer):
            name = self._text(entry, "name")
            label_id = self._text(entry, "id")
            if name and label_id is not None and name not in result:
                result[name] = label_id
        self.logger.debug("Read %d labels of %s.", len(result), self.name)
        return result

    def label_ids(self, names: List[str], operation: str) -> List[str]:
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
        known = self.labels(operation)
        board_id = self.require(operation)
        ids: List[str] = []
        for name in names:
            if name not in known:
                answer = self.api.request(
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
                known[name] = created
                self.logger.info("Created the Trello label %s.", name)
            ids.append(known[name])
        return ids

    def members(self, operation: str) -> List[ToolAccount]:
        """Read the members of the board.

        Args:
            operation (str): The operation, for the errors and the logs.

        Returns:
            List[ToolAccount]: The members, in Trello's order.
        """
        board_id = self.require(operation)
        answer = self.api.request(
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

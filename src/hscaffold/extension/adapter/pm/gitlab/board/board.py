from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.gitlab.client.client import GitLabIssueClient
from hscaffold.extension.adapter.pm.gitlab.reader.reader import GitLabIssueReader
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolRefusedError
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard


class GitLabIssueBoard:
    """Find or create the issue board of a GitLab project, its lists and its labels.

    Attributes:
        BOARD_NAME (ClassVar[str]): The only board that is read or changed.
        LABEL_COLOUR (ClassVar[str]): The colour of a label that is created.
        BAD_BOARD_CAUSE (ClassVar[str]): The cause of a board that GitLab describes in an unexpected shape.
        BAD_LABEL_CAUSE (ClassVar[str]): The cause of a label that GitLab describes in an unexpected shape.
        BAD_ACTION (ClassVar[str]): What a person does about an answer of an unexpected shape.
        client (GitLabIssueClient): The client of the project.
        found (Dict[str, JsonValue]): The board named ``BOARD_NAME``, empty until it is found, kept once found.
        logger (Logger): Logger of the board.

    Notes:
        - Only the board named ``BOARD_NAME`` is read or changed: a board a person made is left alone.
        - A list, a label or a board is created once, and nothing is ever deleted.
        - ``columns``, ``url`` and a search for the board create nothing.
        - **A project that GitLab does not have is refused and never created.**
    """

    BOARD_NAME: ClassVar[str] = "Roadmap"
    LABEL_COLOUR: ClassVar[str] = "#ededed"
    BAD_BOARD_CAUSE: ClassVar[str] = "GitLab answered {operation} with a board of an unexpected shape."
    BAD_LABEL_CAUSE: ClassVar[str] = "GitLab answered {operation} with a label of an unexpected shape."
    BAD_ACTION: ClassVar[str] = "Check project-management.site and project-management.project, then try again."

    def __init__(self, client: GitLabIssueClient, logger: Optional[Logger] = None) -> None:
        """Create the board, which makes no call.

        Args:
            client (GitLabIssueClient): The client of the project.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.client = client
        self.found: Dict[str, JsonValue] = {}
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_int(self, value: JsonValue) -> bool:
        """Tell whether a value is an integer other than a boolean.

        Args:
            value (JsonValue): The raw value.

        Returns:
            bool: ``True`` for an ``int`` that is no ``bool``.
        """
        return isinstance(value, int) and not isinstance(value, bool)

    def _unsupported(self, operation: str, cause: str) -> SEProjectToolRefusedError:
        """Log an answer of an unexpected shape and build its error, for ``raise self._unsupported(...)``.

        Args:
            operation (str): The operation that failed.
            cause (str): The sentence that names what went wrong, with ``{operation}`` in it.

        Returns:
            SEProjectToolRefusedError: The error, to raise.
        """
        self.logger.error("GitLab board operation %s failed: unexpected answer.", operation)
        return SEProjectToolRefusedError(
            self.client.ADAPTER_ID, operation, cause.format(operation=operation), self.BAD_ACTION
        )

    def _identifier(self, operation: str, item: Dict[str, JsonValue], cause: str) -> int:
        """Return the id of a board or a label.

        Args:
            operation (str): The operation that asks.
            item (Dict[str, JsonValue]): The board or label.
            cause (str): The cause to give when the id is not a number.

        Returns:
            int: The id.

        Raises:
            SEProjectToolRefusedError: If the id is not an integer.
        """
        identifier = item.get("id")
        if not isinstance(identifier, int) or isinstance(identifier, bool):
            raise self._unsupported(operation, cause)
        self.logger.debug("Read the id of a GitLab board object for %s.", operation)
        return identifier

    def _position(self, entry: Dict[str, JsonValue]) -> int:
        """Return the position of a list.

        Args:
            entry (Dict[str, JsonValue]): The list.

        Returns:
            int: The position, ``0`` when it is not a number.
        """
        position = entry.get("position")
        self.logger.debug("Read the position of a GitLab list.")
        return position if isinstance(position, int) and not isinstance(position, bool) else 0

    def _search(self, operation: str) -> Dict[str, JsonValue]:
        """Read the boards again and keep the one named ``BOARD_NAME``.

        Args:
            operation (str): The operation that asks.

        Returns:
            Dict[str, JsonValue]: The board, empty when the project has none of that name.
        """
        boards = self.client.get_all(operation, self.client.project_path(operation, "/boards"))
        for board in boards:
            if board.get("name") == self.BOARD_NAME:
                self.found = board
                self.logger.debug("Found the GitLab board %s.", self.BOARD_NAME)
                return self.found
        self.logger.debug("The project has no GitLab board named %s.", self.BOARD_NAME)
        return self.found

    def _board(self, operation: str) -> Dict[str, JsonValue]:
        """Return the board, reading it again while it is not found.

        Args:
            operation (str): The operation that asks.

        Returns:
            Dict[str, JsonValue]: The board, empty when there is none.
        """
        if self.found:
            self.logger.debug("Kept the GitLab board %s.", self.BOARD_NAME)
            return self.found
        return self._search(operation)

    def _list_labels(self, operation: str) -> List[str]:
        """Return the labels of the lists of the board, by position.

        Args:
            operation (str): The operation that asks.

        Returns:
            List[str]: The label names.
        """
        raw = self._board(operation).get("lists")
        entries = [entry for entry in raw if isinstance(entry, dict)] if isinstance(raw, list) else []
        names: List[str] = []
        for entry in sorted(entries, key=self._position):
            label = entry.get("label")
            name = label.get("name") if isinstance(label, dict) else None
            if isinstance(name, str):
                names.append(name)
        self.logger.debug("The board has %d lists.", len(names))
        return names

    def _wanted(self, mapping: ColumnMapping) -> List[str]:
        """Return the columns that need a label and a list, once each, in state order.

        Args:
            mapping (ColumnMapping): The columns of the ticket states.

        Returns:
            List[str]: The columns, without ``Open`` and ``Closed``.
        """
        wanted: List[str] = []
        for state in ColumnMapping.STATES:
            column = mapping.column_for(state)
            if column in (GitLabIssueReader.OPEN_COLUMN, GitLabIssueReader.CLOSED_COLUMN):
                continue
            if column not in wanted:
                wanted.append(column)
        self.logger.debug("The mapping needs %d lists.", len(wanted))
        return wanted

    ############################
    # Publicly Exposed Methods #
    ############################

    def columns(self, operation: str) -> List[str]:
        """Return the columns of the board, creating nothing.

        Args:
            operation (str): The operation that asks.

        Returns:
            List[str]: ``Open``, the labels of the lists by position, then ``Closed``.
        """
        names = self._list_labels(operation)
        self.logger.debug("Read %d columns of the GitLab board.", len(names) + 2)
        return [GitLabIssueReader.OPEN_COLUMN, *names, GitLabIssueReader.CLOSED_COLUMN]

    def url(self, operation: str) -> str:
        """Return the address of the board, creating nothing.

        Args:
            operation (str): The operation that asks.

        Returns:
            str: ``<project web_url>/-/boards/<id>``, or ``<project web_url>/-/boards`` with no board.

        Raises:
            SEProjectToolRefusedError: If the project has no address or the board has no number.
        """
        web_url = self.client.details(operation).get("web_url")
        if not isinstance(web_url, str) or not web_url:
            raise self._unsupported(operation, self.BAD_BOARD_CAUSE)
        board = self._board(operation)
        self.logger.debug("Built the address of the GitLab board for %s.", operation)
        if not board:
            return f"{web_url.rstrip('/')}/-/boards"
        identifier = self._identifier(operation, board, self.BAD_BOARD_CAUSE)
        return f"{web_url.rstrip('/')}/-/boards/{identifier}"

    def ensure_labels(self, operation: str, labels: List[str]) -> Dict[str, int]:
        """Create each missing label once and return the id of every label asked for.

        Args:
            operation (str): The operation that asks.
            labels (List[str]): The label names.

        Returns:
            Dict[str, int]: The id of each label, by name.

        Raises:
            SEProjectToolRefusedError: If a label is of an unexpected shape.
        """
        path = self.client.project_path(operation, "/labels")
        known: Dict[str, int] = {}
        for label in self.client.get_all(operation, path):
            name = label.get("name")
            if isinstance(name, str):
                known[name] = self._identifier(operation, label, self.BAD_LABEL_CAUSE)
        ids: Dict[str, int] = {}
        for name in labels:
            if name not in known:
                created = self.client.request(operation, "POST", path, body={"name": name, "color": self.LABEL_COLOUR})
                if not isinstance(created, dict):
                    raise self._unsupported(operation, self.BAD_LABEL_CAUSE)
                known[name] = self._identifier(operation, created, self.BAD_LABEL_CAUSE)
                self.logger.info("Created the GitLab label %s.", name)
            ids[name] = known[name]
        return ids

    def ensure(self, operation: str, mapping: Optional[ColumnMapping] = None) -> ProjectBoard:
        """Find or create the board and, with a mapping, its missing labels and lists.

        Args:
            operation (str): The operation that asks.
            mapping (Optional[ColumnMapping]): The columns of the ticket states.

        Returns:
            ProjectBoard: The board.

        Raises:
            SEProjectToolRefusedError: If GitLab answers in an unexpected shape.
        """
        self.client.details(operation)
        if not self._board(operation):
            created = self.client.request(
                operation, "POST", self.client.project_path(operation, "/boards"), body={"name": self.BOARD_NAME}
            )
            if not isinstance(created, dict):
                raise self._unsupported(operation, self.BAD_BOARD_CAUSE)
            self.found = created
            self.logger.info("Created the GitLab board %s.", self.BOARD_NAME)
        identifier = self._identifier(operation, self.found, self.BAD_BOARD_CAUSE)
        if mapping is not None:
            self._search(operation)
            present = self._list_labels(operation)
            missing = [column for column in self._wanted(mapping) if column not in present]
            ids = self.ensure_labels(operation, self._wanted(mapping))
            path = self.client.project_path(operation, f"/boards/{identifier}/lists")
            for column in missing:
                self.client.request(operation, "POST", path, body={"label_id": ids[column]})
                self.logger.info("Added the GitLab list %s.", column)
            if missing:
                self.found = {}
                self._search(operation)
        return ProjectBoard(tool_id=str(identifier), name=self.BOARD_NAME, url=self.url(operation))

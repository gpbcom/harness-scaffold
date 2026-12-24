from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from operator import attrgetter
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.gitlab.client.client import GitLabIssueClient
from hscaffold.extension.adapter.pm.gitlab.reader.reader import GitLabIssueReader
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.gitlab.board.board import GitLabBoard
from hscaffold.model.extension.adapter.pm.gitlab.label.label import GitLabLabel
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.label.label import ToolLabel


class GitLabIssueBoard:
    """Find or create the issue board of a GitLab project, its lists and its labels.

    Attributes:
        BOARD_NAME (ClassVar[str]): The only board that is read or changed.
        LABEL_COLOUR (ClassVar[str]): The colour of a label that is created.
        client (GitLabIssueClient): The client of the project.
        found (Optional[GitLabBoard]): The board named ``BOARD_NAME``, ``None`` until it is found, kept once found.
        logger (Logger): Logger of the board.

    Notes:
        - Only the board named ``BOARD_NAME`` is read or changed: a board a person made is left alone.
        - A list, a label or a board is created once, and nothing is ever deleted.
        - ``columns``, ``url`` and a search for the board create nothing.
        - **A project that GitLab does not have is refused and never created.**
    """

    BOARD_NAME: ClassVar[str] = "Roadmap"
    LABEL_COLOUR: ClassVar[str] = "#ededed"

    def __init__(self, client: GitLabIssueClient, logger: Optional[Logger] = None) -> None:
        """Create the board, which makes no call.

        Args:
            client (GitLabIssueClient): The client of the project.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.client = client
        self.found: Optional[GitLabBoard] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _search(self, operation: str) -> Optional[GitLabBoard]:
        """Read the boards again and keep the one named ``BOARD_NAME``.

        Args:
            operation (str): The operation that asks.

        Returns:
            Optional[GitLabBoard]: The board, ``None`` when the project has none of that name.
        """
        path = self.client.project_path(operation, "/boards")
        for board in self.client.get_all(operation, path, GitLabBoard):
            if board.name == self.BOARD_NAME:
                self.found = board
                self.logger.debug("Found the GitLab board %s.", self.BOARD_NAME)
                return self.found
        self.logger.debug("The project has no GitLab board named %s.", self.BOARD_NAME)
        return self.found

    def _board(self, operation: str) -> Optional[GitLabBoard]:
        """Return the board, reading it again while it is not found.

        Args:
            operation (str): The operation that asks.

        Returns:
            Optional[GitLabBoard]: The board, ``None`` when there is none.
        """
        if self.found is not None:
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
        board = self._board(operation)
        lists = sorted(board.lists, key=attrgetter("position")) if board is not None else []
        names = [entry.label.name for entry in lists if entry.label is not None]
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
        """
        web_url = self.client.details(operation).web_url
        board = self._board(operation)
        self.logger.debug("Built the address of the GitLab board for %s.", operation)
        if board is None:
            return f"{web_url.rstrip('/')}/-/boards"
        return f"{web_url.rstrip('/')}/-/boards/{board.id}"

    def ensure_labels(self, operation: str, labels: List[str]) -> List[ToolLabel]:
        """Create each missing label once and return every label asked for.

        Args:
            operation (str): The operation that asks.
            labels (List[str]): The label names.

        Returns:
            List[ToolLabel]: One label for each distinct name, in the order first asked for.

        Raises:
            SEProjectToolRefusedError: If GitLab answers a created label in an unexpected shape.
        """
        path = self.client.project_path(operation, "/labels")
        known = {label.name: label for label in self.client.get_all(operation, path, GitLabLabel)}
        ensured: List[ToolLabel] = []
        for name in dict.fromkeys(labels):
            label = known.get(name)
            if label is None:
                body: Dict[str, JsonValue] = {"name": name, "color": self.LABEL_COLOUR}
                label = self.client.request(operation, "POST", path, GitLabLabel, body=body)
                self.logger.info("Created the GitLab label %s.", name)
            ensured.append(ToolLabel(id=str(label.id), name=label.name))
        return ensured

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
        board = self._board(operation)
        if board is None:
            path = self.client.project_path(operation, "/boards")
            board = self.client.request(operation, "POST", path, GitLabBoard, body={"name": self.BOARD_NAME})
            self.found = board
            self.logger.info("Created the GitLab board %s.", self.BOARD_NAME)
        identifier = board.id
        if mapping is not None:
            self._search(operation)
            present = self._list_labels(operation)
            wanted = self._wanted(mapping)
            ensured = dict(zip(wanted, self.ensure_labels(operation, wanted), strict=True))
            missing = [column for column in wanted if column not in present]
            path = self.client.project_path(operation, f"/boards/{identifier}/lists")
            for column in missing:
                self.client.send(operation, "POST", path, body={"label_id": int(ensured[column].id)})
                self.logger.info("Added the GitLab list %s.", column)
            if missing:
                self.found = None
                self._search(operation)
        return ProjectBoard(tool_id=str(identifier), name=self.BOARD_NAME, url=self.url(operation))

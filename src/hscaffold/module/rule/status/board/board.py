from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.module.rule.status.count.count import TicketStateCount


class BoardCountFile:
    """The board's local cache of items, read to count the tickets of each state (E-F6-01).

    Attributes:
        RELATIVE_PATH (ClassVar[str]): The path of the cache, in the Git common folder.
        STATE_ORDER (ClassVar[List[TicketState]]): The states, in the order the counts are given.
        git_dir (Path): The Git common folder that holds the cache.
        logger (Logger): The logger of the file.

    Notes:
        - The cache is written by the board adapter and may be absent.
        - Nothing is written here, and no content of the cache is logged.
    """

    RELATIVE_PATH: ClassVar[str] = "hscaffold/board-items.json"
    STATE_ORDER: ClassVar[List[TicketState]] = [
        TicketState.BACKLOG,
        TicketState.READY,
        TicketState.PLANNED,
        TicketState.RUNNING,
        TicketState.IN_REVIEW,
        TicketState.DONE,
    ]

    def __init__(self, git_dir: Path, logger: Optional[Logger] = None) -> None:
        """Create the file reader.

        Args:
            git_dir (Path): The Git common folder that holds the cache.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.git_dir = git_dir
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _read(self, path: Path) -> Optional[JsonValue]:
        """Read and parse the cache.

        Args:
            path (Path): The cache file.

        Returns:
            Optional[JsonValue]: The parsed data, or ``None`` when it cannot be read.
        """
        try:
            data: JsonValue = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, ValueError) as error:
            self.logger.warning("Cannot read the board cache %s: %s.", path, type(error).__name__)
            return None
        return data

    def _tally(self, items: List[JsonValue]) -> Dict[str, int]:
        """Count the tickets of each state.

        Args:
            items (List[JsonValue]): The items of the cache.

        Returns:
            Dict[str, int]: The count of each state, zeros included, in the fixed order.
        """
        counts = {state.value: 0 for state in self.STATE_ORDER}
        for item in items:
            if not isinstance(item, dict) or item.get("kind") != BoardItemKind.TICKET.value:
                continue
            column = item.get("column")
            if isinstance(column, str) and column in counts:
                counts[column] += 1
        self.logger.debug("Counted the tickets of %d items.", len(items))
        return counts

    ############################
    # Publicly Exposed Methods #
    ############################

    def counts(self) -> Optional[List[TicketStateCount]]:
        """Count the tickets of each state.

        Returns:
            Optional[List[TicketStateCount]]: One count for each state, in the order of ``STATE_ORDER``, or ``None``
            when the cache does not exist or cannot be read.
        """
        path = self.git_dir / self.RELATIVE_PATH
        if not path.exists():
            self.logger.debug("No board cache at %s.", path)
            return None
        data = self._read(path)
        if data is None:
            return None
        items = data.get("items") if isinstance(data, dict) else None
        if not isinstance(items, list):
            self.logger.warning("The board cache %s holds no list of items.", path)
            return None
        tally = self._tally(items)
        return [TicketStateCount(state=state, count=tally[state.value]) for state in self.STATE_ORDER]

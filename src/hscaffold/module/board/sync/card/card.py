from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolColumnError,
    SEProjectToolError,
    SEProjectToolRefusedError,
)
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.register import BoardRegister
from hscaffold.module.board.move.pace.pace import WritePace


class CardAlignment:
    """Move each card whose column on the tool differs from the one the repository gives (UC-F6-02 A1 and A2).

    Attributes:
        MOVE_LINE (ClassVar[str]): The line printed when a card is moved.
        DRY_MOVE_LINE (ClassVar[str]): The line printed for a move a dry run would make.
        COLUMN_LINE (ClassVar[str]): The line printed when the column of a state is not on the tool.
        MISSING_LINE (ClassVar[str]): The line printed when the tool does not know an item.
        PENDING_LINE (ClassVar[str]): The line printed when the moves are kept pending.
        DEGRADED_LINE (ClassVar[str]): The line printed when the tool cannot do an operation.
        NO_COLUMN (ClassVar[str]): What a card in no column is said to be in.
        adapter (ProjectToolAdapter): The project tool.
        console (TerminalConsole): The writer of the console lines.
        pace (WritePace): The pace of the writes (BR-F6-07).
        mapping (ColumnMapping): The column of each state.
        dry_run (bool): Whether the moves are only printed.
        moved (int): The moves the last alignment made, or would make in a dry run.
        queued (int): The moves the last alignment kept pending.
        logger (Logger): Logger instance.
    """

    MOVE_LINE: ClassVar[str] = "Moved {item} from {old} to {new}."
    DRY_MOVE_LINE: ClassVar[str] = "Would move {item} from {old} to {new}."
    COLUMN_LINE: ClassVar[str] = (
        "No move of {item} to {state}: the column {column!r} is not on {adapter}. "  # noqa: E501
        "Check project-management.columns in harness.yaml."
    )
    MISSING_LINE: ClassVar[str] = "{item} is not on {adapter}, so it is not moved."
    PENDING_LINE: ClassVar[str] = (
        "The moves of {items} are pending: {cause} "  # noqa: E501
        "Run hscaffold board sync again."
    )
    DEGRADED_LINE: ClassVar[str] = "{operation}: {reason} Instead: {instead}"
    NO_COLUMN: ClassVar[str] = "no column"

    def __init__(
        self,
        adapter: ProjectToolAdapter,
        console: TerminalConsole,
        pace: WritePace,
        mapping: ColumnMapping,
        dry_run: bool = False,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the alignment.

        Args:
            adapter (ProjectToolAdapter): The project tool.
            console (TerminalConsole): The writer of the console lines.
            pace (WritePace): The pace of the writes.
            mapping (ColumnMapping): The column of each state.
            dry_run (bool): Whether the moves are only printed.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.adapter = adapter
        self.console = console
        self.pace = pace
        self.mapping = mapping
        self.dry_run = dry_run
        self.moved = 0
        self.queued = 0
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _say_degraded(self, roadmap_id: str, degradation: Degradation) -> None:
        """Say that the tool cannot do an operation on an item.

        Args:
            roadmap_id (str): The roadmap id of the item.
            degradation (Degradation): What the tool cannot do, and what to do instead.
        """
        self.logger.warning("The tool degraded %s for %s.", degradation.operation, roadmap_id)
        line = self.DEGRADED_LINE.format(
            operation=degradation.operation, reason=degradation.reason, instead=degradation.instead
        )
        self.console.line(LineKind.WARNING, line)

    def _say_no_column(self, roadmap_id: str, state: TicketState) -> None:
        """Say that an item is not moved because the column of its state is not on the tool.

        Args:
            roadmap_id (str): The roadmap id of the item.
            state (TicketState): The state whose column is missing.
        """
        self.logger.warning("No move of %s, the column of %s is missing.", roadmap_id, state.value)
        line = self.COLUMN_LINE.format(
            item=roadmap_id, state=state.value, column=self.mapping.column_for(state), adapter=self.adapter.ID
        )
        self.console.line(LineKind.WARNING, line)

    def _settle(
        self,
        cache: BoardCache,
        roadmap_id: str,
        state: TicketState,
        item: BoardItem,
        missing: List[TicketState],
    ) -> Optional[BoardCache]:
        """Record an item that needs no write.

        Args:
            cache (BoardCache): The cache.
            roadmap_id (str): The roadmap id of the item.
            state (TicketState): The column the repository gives.
            item (BoardItem): The item on the tool.
            missing (List[TicketState]): The states whose column is not on the tool.

        Returns:
            Optional[BoardCache]: The new cache, or ``None`` when the card has to be moved.
        """
        if item.closed:
            self.logger.debug("%s is closed, so it is not written.", roadmap_id)
            if item.column == state:
                cache = cache.moved(roadmap_id, state)
            return cache.closed_item(roadmap_id)
        if item.column == state:
            self.logger.debug("%s is already in %s.", roadmap_id, state.value)
            return cache.moved(roadmap_id, state)
        if state in missing:
            self._say_no_column(roadmap_id, state)
            return cache
        self.logger.debug("%s has to move to %s.", roadmap_id, state.value)
        return None

    async def _read(self, roadmap_id: str, tool_id: str) -> Optional[BoardItem]:
        """Read an item the tool did not list.

        Args:
            roadmap_id (str): The roadmap id of the item.
            tool_id (str): The id of the item on the tool.

        Returns:
            Optional[BoardItem]: The item, or ``None`` when the tool does not know it or cannot read it.
        """
        try:
            result = await self.adapter.read_item(tool_id)
        except SEProjectToolRefusedError as error:
            self.logger.warning("Skipped %s, which cannot be read after %s.", roadmap_id, type(error).__name__)
            self.console.line(LineKind.WARNING, self.MISSING_LINE.format(item=roadmap_id, adapter=self.adapter.ID))
            return None
        if isinstance(result, Degradation):
            self._say_degraded(roadmap_id, result)
            return None
        self.logger.debug("Read %s, which was not listed.", roadmap_id)
        return result

    async def _move(
        self, cache: BoardCache, roadmap_id: str, tool_id: str, state: TicketState, item: BoardItem
    ) -> BoardCache:
        """Move one card, or say the move in a dry run.

        Args:
            cache (BoardCache): The cache.
            roadmap_id (str): The roadmap id of the item.
            tool_id (str): The id of the item on the tool.
            state (TicketState): The column to move to.
            item (BoardItem): The item on the tool.

        Returns:
            BoardCache: The cache with the card moved, unchanged in a dry run or when the column is missing.

        Raises:
            SEProjectToolError: If the tool fails for any reason but a missing column.
        """
        old = item.column.value if item.column else self.NO_COLUMN
        if self.dry_run:
            self.logger.info("Would move %s to %s.", roadmap_id, state.value)
            line = self.DRY_MOVE_LINE.format(item=roadmap_id, old=old, new=state.value)
            self.console.line(LineKind.INFORMATION, line)
            self.moved += 1
            return cache
        self.pace.wait()
        try:
            result = await self.adapter.move_item(tool_id, state)
        except SEProjectToolColumnError as error:
            self.logger.warning("The tool refused the column of %s with %s.", roadmap_id, type(error).__name__)
            self._say_no_column(roadmap_id, state)
            return cache
        if isinstance(result, Degradation):
            self._say_degraded(roadmap_id, result)
        else:
            self.logger.info("Moved %s to %s.", roadmap_id, state.value)
            self.console.line(LineKind.DONE, self.MOVE_LINE.format(item=roadmap_id, old=old, new=state.value))
        self.moved += 1
        return cache.moved(roadmap_id, state)

    async def _align_card(
        self,
        cache: BoardCache,
        roadmap_id: str,
        tool_id: str,
        state: TicketState,
        item: Optional[BoardItem],
        missing: List[TicketState],
    ) -> BoardCache:
        """Align one card with its column, reading it first when it was not listed.

        Args:
            cache (BoardCache): The cache.
            roadmap_id (str): The roadmap id of the item.
            tool_id (str): The id of the item on the tool.
            state (TicketState): The column the repository gives.
            item (Optional[BoardItem]): The listed item, ``None`` when it was not listed.
            missing (List[TicketState]): The states whose column is not on the tool.

        Returns:
            BoardCache: The new cache.

        Raises:
            SEProjectToolError: If the tool fails in a way that stops the calls.
        """
        found = item if item else await self._read(roadmap_id, tool_id)
        if found is None:
            self.logger.debug("%s is left as it is.", roadmap_id)
            return cache
        settled = self._settle(cache, roadmap_id, state, found, missing)
        if settled is not None:
            self.logger.debug("%s needs no write.", roadmap_id)
            return settled
        return await self._move(cache, roadmap_id, tool_id, state, found)

    ############################
    # Publicly Exposed Methods #
    ############################

    def closable(self, cache: BoardCache, register: BoardRegister, target: BoardCache) -> List[BoardRecord]:
        """Give the records whose item is done in the repository and still open.

        Args:
            cache (BoardCache): The cache.
            register (BoardRegister): The tracked board.
            target (BoardCache): The column the repository gives each item.

        Returns:
            List[BoardRecord]: The records, in register order.
        """
        records = [
            record
            for record in register.items
            if record.tool_id is not None
            and target.state_of(record.roadmap_id) == TicketState.DONE
            and not cache.is_closed(record.roadmap_id)
        ]
        self.logger.debug("%d items can be closed.", len(records))
        return records

    async def align(
        self,
        cache: BoardCache,
        register: BoardRegister,
        items: List[BoardItem],
        target: BoardCache,
        missing: List[TicketState],
    ) -> BoardCache:
        """Move, in register order, each card whose column differs from its target.

        Args:
            cache (BoardCache): The cache.
            register (BoardRegister): The tracked board.
            items (List[BoardItem]): The items the tool listed.
            target (BoardCache): The column the repository gives each item.
            missing (List[TicketState]): The states whose column is not on the tool.

        Returns:
            BoardCache: The new cache.

        Notes:
            - The first tool error stops the calls: the moves left are kept pending and said in one line.
        """
        self.moved = 0
        self.queued = 0
        listed = {item.tool_id: item for item in items}
        failure: Optional[SEProjectToolError] = None
        kept: List[str] = []
        for record in register.items:
            roadmap_id = record.roadmap_id
            state = target.state_of(roadmap_id)
            if record.tool_id is None or state is None:
                continue
            item = listed.get(record.tool_id)
            if failure is None:
                try:
                    cache = await self._align_card(cache, roadmap_id, record.tool_id, state, item, missing)
                    continue
                except SEProjectToolError as error:
                    self.logger.warning("Stopped the moves at %s after %s.", roadmap_id, type(error).__name__)
                    failure = error
            elif item is not None:
                settled = self._settle(cache, roadmap_id, state, item, missing)
                if settled is not None:
                    cache = settled
                    continue
            elif state in missing:
                self._say_no_column(roadmap_id, state)
                continue
            cache = cache.queued(roadmap_id, state)
            kept.append(roadmap_id)
        self.queued = len(kept)
        if failure is not None:
            self.logger.warning("Kept the moves of %s pending.", ", ".join(kept))
            line = self.PENDING_LINE.format(items=", ".join(kept), cause=failure.cause)
            self.console.line(LineKind.WARNING, line)
        self.logger.info("Aligned the cards: %d moves, %d pending.", self.moved, self.queued)
        return cache

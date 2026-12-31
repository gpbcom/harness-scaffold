"""The one call each ticket command makes to move the card of its ticket."""

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.extension.registry.exception import SERegistryError
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolColumnError,
    SEProjectToolError,
    SEProjectToolUnauthorizedError,
)
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.model.module.board.move.enums import BoardMoveOutcome, TicketStep
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.register import BoardRegister
from hscaffold.module.board.board.exception import SEBoardCreationFileInvalid
from hscaffold.module.board.board.file.file import BoardFile
from hscaffold.module.board.column.column import BoardColumn
from hscaffold.module.board.exception import SEBoardConfigRefused, SEBoardModuleOff
from hscaffold.module.board.flow import BoardFlow
from hscaffold.module.board.move.cache.cache import BoardCacheFile
from hscaffold.module.board.move.closing.closing import BoardClosing
from hscaffold.module.board.move.exception import SEBoardMoveCacheUnwritable
from hscaffold.module.board.move.pace.pace import WritePace
from hscaffold.module.board.move.parent.parent import ParentMove
from hscaffold.module.board.move.replay.replay import PendingReplay
from hscaffold.module.board.move.waiting.waiting import WaitingMove


class BoardMove(BoardFlow):
    """Move the card of a ticket on the project tool as the ticket progresses (UC-F6-02, FL-F6-01).

    Attributes:
        NO_ITEM_LINE (ClassVar[str]): The line printed when the ticket has no item on the board.
        COLUMN_LINE (ClassVar[str]): The line printed when the tool lacks the column of the state.
        PENDING_LINE (ClassVar[str]): The line printed when the move is kept to be made later.
        CREDENTIAL_LINE (ClassVar[str]): The line printed when the tool refuses the credential.
        DEGRADED_LINE (ClassVar[str]): The line printed when the tool cannot make the move itself.
        CACHE_LINE (ClassVar[str]): The line printed when the board cache cannot be written.
        adapter (Optional[ProjectToolAdapter]): The project tool, built at the first move when not given.
        board_file (BoardFile): The tracked board file, only read.
        cache_file (BoardCacheFile): The untracked board cache.
        pace (WritePace): The pace that spaces the writes of the tickets a Done move unblocks.
        logger (Logger): Logger instance.

    Notes:
        - A ticket command needs only ``await BoardMove(root, console).step(ticket_id, TicketStep.<STEP>)``.
        - A move to Done also moves to Ready the tickets it unblocked, their writes paced (BR-F6-07).
        - A move never raises and never stops a run: the outcome says what came of it.
        - **No tracked file is ever written** (BR-F6-02), and no assignee is changed.
        - **No credential is logged.**
    """

    NO_ITEM_LINE: ClassVar[str] = (
        "No move of {ticket}: it has no item on the board. "  # noqa: E501
        "Create it with hscaffold board create."
    )
    COLUMN_LINE: ClassVar[str] = (
        "No move of {ticket} to {state}: the column {column!r} is not on {adapter}. "  # noqa: E501
        "Check project-management.columns in harness.yaml."
    )
    PENDING_LINE: ClassVar[str] = (
        "The move of {ticket} to {state} is pending: {cause} "  # noqa: E501
        "The next move replays it."
    )
    CREDENTIAL_LINE: ClassVar[str] = (
        "The move of {ticket} to {state} is pending: {adapter} refused the credential. "  # noqa: E501
        "Set it with hscaffold credentials set."
    )
    DEGRADED_LINE: ClassVar[str] = "{operation}: {reason} Instead: {instead}"
    CACHE_LINE: ClassVar[str] = "The board cache was not written: {cause}"

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        adapter: Optional[ProjectToolAdapter] = None,
        board_file: Optional[BoardFile] = None,
        cache_file: Optional[BoardCacheFile] = None,
        pace: Optional[WritePace] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the move.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            adapter (Optional[ProjectToolAdapter]): The project tool, that of ``harness.yaml`` when ``None``.
            board_file (Optional[BoardFile]): The tracked board file, that of the root when ``None``.
            cache_file (Optional[BoardCacheFile]): The board cache, that of the root when ``None``.
            pace (Optional[WritePace]): The pace of the unblocked tickets' writes, one with no limit when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.adapter = adapter
        self.board_file = board_file if board_file else BoardFile(root)
        self.cache_file = cache_file if cache_file else BoardCacheFile(root)
        self.pace = pace if pace else WritePace()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _config(self) -> Optional[HarnessConfig]:
        """Load the configuration of a project whose board module is on.

        Returns:
            Optional[HarnessConfig]: The configuration, or ``None`` when no card is to be moved.
        """
        try:
            return self.harness()
        except SEBoardModuleOff:
            self.logger.debug("The board module is off, so no card is moved.")
        except SEBoardConfigRefused as error:
            self.logger.warning("No card is moved: the configuration is refused.")
            self.console.line(LineKind.WARNING, error.cause)
        return None

    def _tool(self, config: HarnessConfig, mapping: ColumnMapping) -> Optional[ProjectToolAdapter]:
        """Give the adapter of the project tool, building it at the first move.

        Args:
            config (HarnessConfig): The harness configuration.
            mapping (ColumnMapping): The columns of the ticket states.

        Returns:
            Optional[ProjectToolAdapter]: The adapter, or ``None`` when it cannot be loaded.
        """
        if self.adapter is None:
            try:
                self.adapter = AdapterLookup().project_tool(config, mapping)
            except SERegistryError as error:
                self.logger.warning("No card is moved after %s.", type(error).__name__)
                self.console.line(LineKind.WARNING, error.cause)
                return None
        self.logger.debug("Moving cards with %s.", self.adapter.ID)
        return self.adapter

    def _record(self, ticket_id: str) -> Tuple[BoardRegister, Optional[BoardRecord]]:
        """Read the tracked board and find the item of a ticket.

        Args:
            ticket_id (str): The roadmap id of the ticket.

        Returns:
            Tuple[BoardRegister, Optional[BoardRecord]]: The board, and the record when it has an item.
        """
        try:
            register = self.board_file.read()
        except SEBoardCreationFileInvalid as error:
            self.logger.warning("The board file gives no item after %s.", type(error).__name__)
            register = BoardRegister()
        record = register.find(ticket_id)
        if record is None or record.tool_id is None:
            self.logger.warning("%s has no item on the board.", ticket_id)
            self.console.line(LineKind.WARNING, self.NO_ITEM_LINE.format(ticket=ticket_id))
            return register, None
        self.logger.debug("Found the item of %s.", ticket_id)
        return register, record

    def _no_column(
        self, adapter: ProjectToolAdapter, ticket_id: str, state: TicketState, column: str
    ) -> BoardMoveOutcome:
        """Report that the tool lacks the column of a state.

        Args:
            adapter (ProjectToolAdapter): The project tool.
            ticket_id (str): The roadmap id of the ticket.
            state (TicketState): The state the card was to be moved to.
            column (str): The column of the state.

        Returns:
            BoardMoveOutcome: ``COLUMN_MISSING``.
        """
        self.logger.warning("%s is not moved: the column of %s is missing.", ticket_id, state.value)
        line = self.COLUMN_LINE.format(ticket=ticket_id, state=state.value, column=column, adapter=adapter.ID)
        self.console.line(LineKind.WARNING, line)
        return BoardMoveOutcome.COLUMN_MISSING

    def _write(self, cache: BoardCache) -> None:
        """Write the board cache, reporting a failure without stopping the run.

        Args:
            cache (BoardCache): The cache.
        """
        try:
            self.cache_file.write(cache)
        except SEBoardMoveCacheUnwritable as error:
            self.logger.warning("The board cache is not written.")
            self.console.line(LineKind.WARNING, self.CACHE_LINE.format(cause=error.cause))
            return
        self.logger.debug("Kept the board cache.")

    async def _send(
        self,
        adapter: ProjectToolAdapter,
        mapping: ColumnMapping,
        cache: BoardCache,
        record: BoardRecord,
        state: TicketState,
    ) -> Tuple[BoardCache, BoardMoveOutcome]:
        """Move the item of a ticket on the tool and record what came of it.

        Args:
            adapter (ProjectToolAdapter): The project tool.
            mapping (ColumnMapping): The columns of the ticket states.
            cache (BoardCache): The cache.
            record (BoardRecord): The record of the ticket, which has an item.
            state (TicketState): The state to move the card to.

        Returns:
            Tuple[BoardCache, BoardMoveOutcome]: The new cache and the outcome.
        """
        ticket_id = record.roadmap_id
        try:
            column = await BoardColumn().missing(adapter, mapping, state)
            if column is not None:
                return cache, self._no_column(adapter, ticket_id, state, column)
            result = await adapter.move_item(str(record.tool_id), state)
        except SEProjectToolColumnError:
            return cache, self._no_column(adapter, ticket_id, state, mapping.column_for(state))
        except SEProjectToolUnauthorizedError:
            self.logger.warning("The move of %s is pending: the credential is refused.", ticket_id)
            line = self.CREDENTIAL_LINE.format(ticket=ticket_id, state=state.value, adapter=adapter.ID)
            self.console.line(LineKind.WARNING, line)
            return cache.queued(ticket_id, state), BoardMoveOutcome.PENDING
        except SEProjectToolError as error:
            self.logger.warning("The move of %s is pending after %s.", ticket_id, type(error).__name__)
            line = self.PENDING_LINE.format(ticket=ticket_id, state=state.value, cause=error.cause)
            self.console.line(LineKind.WARNING, line)
            return cache.queued(ticket_id, state), BoardMoveOutcome.PENDING
        if isinstance(result, Degradation):
            self.logger.warning("The move of %s is degraded.", ticket_id)
            line = self.DEGRADED_LINE.format(operation=result.operation, reason=result.reason, instead=result.instead)
            self.console.line(LineKind.WARNING, line)
            return cache.moved(ticket_id, state), BoardMoveOutcome.DEGRADED
        self.logger.info("Moved %s to %s.", ticket_id, state.value)
        return cache.moved(ticket_id, state), BoardMoveOutcome.MOVED

    async def _follow(
        self,
        config: HarnessConfig,
        adapter: ProjectToolAdapter,
        cache: BoardCache,
        register: BoardRegister,
        record: BoardRecord,
        state: TicketState,
    ) -> BoardCache:
        """Move the epic and the phase of a moved ticket, the tickets it unblocks, and close what is done.

        Args:
            config (HarnessConfig): The harness configuration.
            adapter (ProjectToolAdapter): The project tool.
            cache (BoardCache): The cache, which holds the new column of the ticket.
            register (BoardRegister): The tracked board.
            record (BoardRecord): The record of the ticket.
            state (TicketState): The column of the ticket.

        Returns:
            BoardCache: The new cache.
        """
        cache = await ParentMove(adapter, self.console).follow(cache, register, record)
        if state == TicketState.DONE:
            self.logger.debug("Moving the tickets that waited on %s.", record.roadmap_id)
            cache = await WaitingMove(adapter, self.console, self.pace).unblock(cache, register, record)
            if config.board is None or config.board.close_done:
                self.logger.debug("Closing what %s leaves done.", record.roadmap_id)
                cache = await BoardClosing(adapter, self.console).close(cache, register, record)
        return cache

    ############################
    # Publicly Exposed Methods #
    ############################

    def state_of(self, step: TicketStep) -> TicketState:
        """Name the state a ticket is in at a step of its commands.

        Args:
            step (TicketStep): The step a ticket command reached.

        Returns:
            TicketState: The new state of the ticket.
        """
        match step:
            case TicketStep.PLAN_WRITTEN:
                return TicketState.PLANNED
            case TicketStep.RUN_STARTED:
                return TicketState.RUNNING
            case TicketStep.PULL_REQUEST_OPEN:
                return TicketState.IN_REVIEW
            case TicketStep.MERGED:
                return TicketState.DONE

    async def step(self, ticket_id: str, step: TicketStep) -> BoardMoveOutcome:
        """Move the card of a ticket that reached a step.

        Args:
            ticket_id (str): The roadmap id of the ticket.
            step (TicketStep): The step a ticket command reached.

        Returns:
            BoardMoveOutcome: What came of the move.
        """
        state = self.state_of(step)
        self.logger.debug("%s reached the step %s.", ticket_id, step.value)
        return await self.move(ticket_id, state)

    async def move(self, ticket_id: str, state: TicketState) -> BoardMoveOutcome:
        """Move the card of a ticket to the column of a state, and its epic and phase with it.

        Args:
            ticket_id (str): The roadmap id of the ticket.
            state (TicketState): The new state of the ticket.

        Returns:
            BoardMoveOutcome: What came of the move.
        """
        config = self._config()
        if config is None:
            return BoardMoveOutcome.OFF
        match config.project_management.tool:
            case ProjectManagementTool.NONE:
                self.logger.debug("No project tool, so no card is moved.")
                return BoardMoveOutcome.NO_TOOL
        mapping = BoardColumn().mapping(config)
        adapter = self._tool(config, mapping)
        if adapter is None:
            return BoardMoveOutcome.OFF
        register, record = self._record(ticket_id)
        if record is None:
            return BoardMoveOutcome.NO_ITEM
        cache = await PendingReplay(adapter).replay(self.cache_file.read(), register, skip=ticket_id)
        waiting = any(move.roadmap_id == ticket_id for move in cache.pending)
        if cache.state_of(ticket_id) == state and not waiting:
            self.logger.debug("%s is already %s.", ticket_id, state.value)
            self._write(cache)
            return BoardMoveOutcome.UNCHANGED
        cache, outcome = await self._send(adapter, mapping, cache, record, state)
        if outcome in (BoardMoveOutcome.MOVED, BoardMoveOutcome.DEGRADED):
            cache = await self._follow(config, adapter, cache, register, record, state)
        self._write(cache)
        self.logger.info("The move of %s to %s ended as %s.", ticket_id, state.value, outcome.value)
        return outcome

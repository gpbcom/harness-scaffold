"""The flow of ``hscaffold board sync``."""

from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolError, SEProjectToolUnauthorizedError
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.register import BoardRegister
from hscaffold.module.board.board.file.file import BoardFile
from hscaffold.module.board.column.column import BoardColumn
from hscaffold.module.board.flow import BoardFlow
from hscaffold.module.board.move.cache.cache import BoardCacheFile
from hscaffold.module.board.move.closing.closing import BoardClosing
from hscaffold.module.board.move.exception import SEBoardMoveCacheUnwritable
from hscaffold.module.board.move.pace.pace import WritePace
from hscaffold.module.board.sync.card.card import CardAlignment
from hscaffold.module.board.sync.exception import SEBoardSyncToolFailed
from hscaffold.module.board.sync.state.state import TicketStates


class BoardSync(BoardFlow):
    """Bring the board of the project tool back to what the repository says (UC-F6-02 A1, A2 and A4).

    Attributes:
        NO_TOOL_LINE (ClassVar[str]): The line printed when no project-management tool is set.
        EMPTY_LINE (ClassVar[str]): The line printed when the board has no item.
        INCONSISTENT_LINE (ClassVar[str]): The line printed for a Done ticket with a prerequisite that is not Done.
        SYNCED_LINE (ClassVar[str]): The line printed when the sync is done.
        DRY_CLOSE_LINE (ClassVar[str]): The line printed for a close a dry run would make.
        DRY_RUN_LINE (ClassVar[str]): The line that ends a dry run.
        CACHE_LINE (ClassVar[str]): The line printed when the board cache cannot be written.
        dry_run (bool): Whether nothing is written.
        adapter (Optional[ProjectToolAdapter]): The project tool, built by ``sync`` when not given.
        board_file (BoardFile): The tracked board file, only read.
        cache_file (BoardCacheFile): The untracked board cache.
        states (Optional[TicketStates]): The reader of the repository's columns, built by ``sync`` when not given.
        pace (WritePace): The pace of the writes (BR-F6-07).
        moved (int): The moves the sync made, or would make in a dry run.
        closed (int): The items the sync closed.
        pending (int): The moves the sync kept pending.
        logger (Logger): Logger instance.

    Notes:
        - **No tracked file is ever written** (BR-F6-02), and no assignee is changed.
        - **No credential is logged.**
        - The cache is written only when it differs from the one read, so a second run changes no file.
    """

    NO_TOOL_LINE: ClassVar[str] = "No project-management tool is set: no card is moved."
    EMPTY_LINE: ClassVar[str] = "The board has no item: create it with hscaffold board create."
    INCONSISTENT_LINE: ClassVar[str] = (
        "{ticket} is Done, but its prerequisite {prerequisite} is not. "  # noqa: E501
        "The card stays Done."
    )
    SYNCED_LINE: ClassVar[str] = "Synced {items} items: {moved} moved, {closed} closed, {pending} pending."
    DRY_CLOSE_LINE: ClassVar[str] = "Would close {item}."
    DRY_RUN_LINE: ClassVar[str] = "Dry run: {moves} moves and {closes} closes would be made, and nothing was written."
    CACHE_LINE: ClassVar[str] = "The board cache was not written: {cause}"

    def __init__(
        self,
        root: Path,
        dry_run: bool = False,
        console: Optional[TerminalConsole] = None,
        adapter: Optional[ProjectToolAdapter] = None,
        board_file: Optional[BoardFile] = None,
        cache_file: Optional[BoardCacheFile] = None,
        states: Optional[TicketStates] = None,
        pace: Optional[WritePace] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            dry_run (bool): Write nothing.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            adapter (Optional[ProjectToolAdapter]): The project tool, that of ``harness.yaml`` when ``None``.
            board_file (Optional[BoardFile]): The tracked board file, that of the root when ``None``.
            cache_file (Optional[BoardCacheFile]): The board cache, that of the root when ``None``.
            states (Optional[TicketStates]): The reader of the columns, that of the root when ``None``.
            pace (Optional[WritePace]): The pace of the writes, one that never waits when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.dry_run = dry_run
        self.adapter = adapter
        self.board_file = board_file if board_file else BoardFile(root)
        self.cache_file = cache_file if cache_file else BoardCacheFile(root)
        self.states = states
        self.pace = pace if pace else WritePace()
        self.moved = 0
        self.closed = 0
        self.pending = 0
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _report_inconsistent(self, register: BoardRegister, target: BoardCache) -> None:
        """Report each Done ticket that has a prerequisite that is not Done (FL-F6-01).

        Args:
            register (BoardRegister): The tracked board.
            target (BoardCache): The column the repository gives each item.
        """
        for record in register.items:
            if record.kind != BoardItemKind.TICKET or target.state_of(record.roadmap_id) != TicketState.DONE:
                continue
            open_ids = [item for item in record.blocked_by if target.state_of(item) != TicketState.DONE]
            if open_ids:
                self.logger.warning("%s is done before its prerequisite %s.", record.roadmap_id, open_ids[0])
                line = self.INCONSISTENT_LINE.format(ticket=record.roadmap_id, prerequisite=open_ids[0])
                self.console.line(LineKind.WARNING, line)
        self.logger.debug("Checked the prerequisites of the done tickets.")

    def _read_tool(
        self, adapter: ProjectToolAdapter, mapping: ColumnMapping
    ) -> Tuple[List[TicketState], List[BoardItem]]:
        """Read the columns and the items of the tool.

        Args:
            adapter (ProjectToolAdapter): The project tool.
            mapping (ColumnMapping): The column of each state.

        Returns:
            Tuple[List[TicketState], List[BoardItem]]: The states whose column is missing, and the items.

        Raises:
            SEBoardSyncToolFailed: If the tool refuses the credential or cannot be read.
        """
        try:
            missing = adapter.check_columns(mapping)
            items = adapter.list_items()
        except SEProjectToolUnauthorizedError as error:
            self.logger.error("The %s tool refused the credential.", adapter.ID)
            raise SEBoardSyncToolFailed(
                f"The tool {adapter.ID} refused the credential.",
                f"Set the credential of {adapter.ID} with hscaffold credentials set.",
            ) from error
        except SEProjectToolError as error:
            self.logger.error("The %s tool cannot be read (%s).", adapter.ID, type(error).__name__)
            raise SEBoardSyncToolFailed(
                f"The tool {adapter.ID} cannot be read: {error.cause}",
                "Run hscaffold board sync again.",
            ) from error
        self.logger.info("Read %d items from %s.", len(items), adapter.ID)
        return missing, items

    def _preview(self, records: List[BoardRecord]) -> None:
        """Print what a dry run would close, and its summary.

        Args:
            records (List[BoardRecord]): The records that would be closed.
        """
        for record in records:
            self.console.line(LineKind.INFORMATION, self.DRY_CLOSE_LINE.format(item=record.roadmap_id))
        line = self.DRY_RUN_LINE.format(moves=self.moved, closes=len(records))
        self.console.line(LineKind.INFORMATION, line)
        self.logger.info("A dry run would make %d moves and %d closes.", self.moved, len(records))

    def _close(
        self, adapter: ProjectToolAdapter, cache: BoardCache, register: BoardRegister, target: BoardCache
    ) -> BoardCache:
        """Close what the done tickets leave done, and count the items closed.

        Args:
            adapter (ProjectToolAdapter): The project tool.
            cache (BoardCache): The cache after the alignment.
            register (BoardRegister): The tracked board.
            target (BoardCache): The column the repository gives each item.

        Returns:
            BoardCache: The new cache.
        """
        before = cache
        closing = BoardClosing(adapter, self.console)
        for record in register.items:
            if record.kind == BoardItemKind.TICKET and target.state_of(record.roadmap_id) == TicketState.DONE:
                cache = closing.close(cache, register, record)
        self.closed = sum(
            1 for item in register.items if cache.is_closed(item.roadmap_id) and not before.is_closed(item.roadmap_id)
        )
        self.logger.info("Closed %d items.", self.closed)
        return cache

    def _write(self, cache: BoardCache, old: BoardCache) -> ExitCode:
        """Write the board cache when it changed.

        Args:
            cache (BoardCache): The new cache.
            old (BoardCache): The cache as it was read.

        Returns:
            ExitCode: ``FAILURE`` when the cache cannot be written, else ``SUCCESS``.
        """
        if cache == old:
            self.logger.debug("The board cache is unchanged.")
            return ExitCode.SUCCESS
        try:
            self.cache_file.write(cache)
        except SEBoardMoveCacheUnwritable as error:
            self.logger.warning("The board cache is not written.")
            self.console.line(LineKind.WARNING, self.CACHE_LINE.format(cause=error.cause))
            return ExitCode.FAILURE
        self.logger.debug("Kept the board cache.")
        return ExitCode.SUCCESS

    async def _sync_board(
        self, config: HarnessConfig, adapter: ProjectToolAdapter, mapping: ColumnMapping, register: BoardRegister
    ) -> ExitCode:
        """Align the cards of a board that has items, then close what is done.

        Args:
            config (HarnessConfig): The harness configuration.
            adapter (ProjectToolAdapter): The project tool.
            mapping (ColumnMapping): The column of each state.
            register (BoardRegister): The tracked board.

        Returns:
            ExitCode: ``FAILURE`` when a move is pending or the cache cannot be written, else ``SUCCESS``.

        Raises:
            SEBoardSyncToolFailed: If the tool refuses the credential or cannot be read.
        """
        if self.states is None:
            self.states = TicketStates(self.root, config.git.development_branch)
        old = self.cache_file.read()
        target = await self.states.recompute(register, old)
        self._report_inconsistent(register, target)
        self.logger.debug("Reading the tool off the event loop.")
        missing, items = await asyncio.to_thread(self._read_tool, adapter, mapping)
        alignment = CardAlignment(adapter, self.console, self.pace, mapping, self.dry_run)
        self.logger.debug("Aligning the cards off the event loop.")
        cache = await asyncio.to_thread(alignment.align, BoardCache(), register, items, target, missing)
        self.moved = alignment.moved
        self.pending = alignment.queued
        close_done = config.board is None or config.board.close_done
        if self.dry_run:
            self._preview(alignment.closable(cache, register, target) if close_done else [])
            return ExitCode.SUCCESS
        if close_done:
            self.logger.debug("Closing what is done off the event loop.")
            cache = await asyncio.to_thread(self._close, adapter, cache, register, target)
        outcome = self._write(cache, old)
        line = self.SYNCED_LINE.format(
            items=len(register.items), moved=self.moved, closed=self.closed, pending=self.pending
        )
        self.console.line(LineKind.DONE, line)
        self.logger.info("Synced the board: %d moved, %d closed, %d pending.", self.moved, self.closed, self.pending)
        return ExitCode.FAILURE if self.pending else outcome

    ############################
    # Publicly Exposed Methods #
    ############################

    async def sync(self) -> ExitCode:
        """Recompute every column from the repository, move the cards that differ and close what is done.

        Returns:
            ExitCode: ``FAILURE`` when a move is pending or the cache cannot be written, else ``SUCCESS``.

        Raises:
            SEBoardConfigRefused: If ``harness.yaml`` cannot be used.
            SEBoardModuleOff: If the board module is off.
            SERegistryError: If the adapter of the project tool cannot be loaded.
            SEBoardCreationFileInvalid: If the board file cannot be read.
            SEBoardSyncToolFailed: If the tool refuses the credential or cannot be read.
        """
        config = self.harness()
        match config.project_management.tool:
            case ProjectManagementTool.NONE:
                self.logger.info("No project-management tool is set.")
                self.console.line(LineKind.INFORMATION, self.NO_TOOL_LINE)
                return ExitCode.SUCCESS
        mapping = BoardColumn().mapping(config)
        if self.adapter is None:
            self.adapter = AdapterLookup().project_tool(config, mapping)
        register = self.board_file.read()
        if not register.items:
            self.logger.warning("The board has no item.")
            self.console.line(LineKind.WARNING, self.EMPTY_LINE)
            return ExitCode.SUCCESS
        return await self._sync_board(config, self.adapter, mapping, register)

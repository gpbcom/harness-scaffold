"""The flow behind ``hscaffold board``, which shows the board in the terminal."""

from __future__ import annotations

# Standard library imports
import asyncio
import json
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.view.board.board import BoardScreenView
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.extension.registry.exception import SERegistryError
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.model.module.board.claim.register.register import ClaimRegister
from hscaffold.model.module.board.view.enums import BoardDataSource
from hscaffold.model.module.board.view.screen.screen import BoardScreen
from hscaffold.module.board.board.exception import SEBoardCreationRoadmapMalformed, SEBoardCreationRoadmapMissing
from hscaffold.module.board.board.outline.outline import BoardOutline
from hscaffold.module.board.claim.exception import SEClaimError
from hscaffold.module.board.claim.file.file import ClaimFile
from hscaffold.module.board.column.column import BoardColumn
from hscaffold.module.board.flow import BoardFlow
from hscaffold.module.board.move.cache.cache import BoardCacheFile
from hscaffold.module.board.view.advice.advice import BoardAdvice
from hscaffold.module.board.view.link.link import TicketLinkReader
from hscaffold.module.board.view.screen.screen import BoardScreenBuilder
from hscaffold.module.board.view.state.done.done import BoardDoneTickets
from hscaffold.module.board.view.state.record.record import BoardRunRecord
from hscaffold.module.board.view.state.state import TicketStateReader
from hscaffold.module.board.view.sync.sync import BoardSync
from hscaffold.module.ticket.start.rule.rule import StartRule


class BoardView(BoardFlow):
    """Show the board of the project in the terminal (UC-F6-03, S-F6-01).

    Attributes:
        CONFIG_FILE (ClassVar[str]): The configuration file, in the project root.
        SYNC_LINE (ClassVar[str]): What is said before the board tool is read.
        ERROR_LINE (ClassVar[str]): What is said when the roadmap cannot be read.
        PHASE_LINE (ClassVar[str]): What is said when the phase asked for is unknown.
        root (Path): The project root.
        console (TerminalConsole): The console everything is printed through.
        adapter (Optional[ProjectToolAdapter]): The board tool, built from ``harness.yaml`` when ``None``.
        host (Optional[GitHostAdapter]): The Git host, built from ``harness.yaml`` when ``None``.
        cache_file (BoardCacheFile): The board cache.
        outline (BoardOutline): The reader of the roadmap records.
        rule (Optional[StartRule]): The start rule of the advice, its own default when ``None``.
        logger (Logger): The logger of the flow.

    Notes:
        - **No tracked file is ever written** (BR-F6-02): the only write is the board cache, in the Git folder.
        - Without ``--sync`` the board tool is never built or called (NFR-PERF-06).
    """

    SYNC_LINE: ClassVar[str] = "Syncing the board with {tool}..."
    ERROR_LINE: ClassVar[str] = "The board cannot be read: no cache, no tool and no roadmap."
    PHASE_LINE: ClassVar[str] = "No phase {phase} in the roadmap."

    def __init__(
        self,
        root: Path,
        plain: bool = False,
        console: Optional[TerminalConsole] = None,
        adapter: Optional[ProjectToolAdapter] = None,
        host: Optional[GitHostAdapter] = None,
        cache_file: Optional[BoardCacheFile] = None,
        outline: Optional[BoardOutline] = None,
        rule: Optional[StartRule] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            plain (bool): Whether plain output is asked for, used when no console is given.
            console (Optional[TerminalConsole]): The console, one probing the terminal when ``None``.
            adapter (Optional[ProjectToolAdapter]): The board tool, built only when needed if ``None``.
            host (Optional[GitHostAdapter]): The Git host, built only when needed if ``None``.
            cache_file (Optional[BoardCacheFile]): The board cache, the one of the root when ``None``.
            outline (Optional[BoardOutline]): The roadmap reader, the one of the root when ``None``.
            rule (Optional[StartRule]): The start rule of the advice, its own default when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(root, console if console else TerminalConsole(ModeProbe(plain=plain)))
        self.adapter = adapter
        self.host = host
        self.cache_file = cache_file if cache_file else BoardCacheFile(root)
        self.outline = outline if outline else BoardOutline(root)
        self.rule = rule
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _tool_name(self, config: HarnessConfig) -> Optional[str]:
        """Give the name of the configured board tool.

        Args:
            config (HarnessConfig): The harness configuration.

        Returns:
            Optional[str]: The name, ``None`` when no tool is configured.
        """
        tool = config.project_management.tool
        self.logger.debug("The configured board tool is %s.", tool.value)
        return None if tool is ProjectManagementTool.NONE else tool.value

    def _age_s(self) -> Optional[int]:
        """Give the age of the board cache file.

        Returns:
            Optional[int]: The whole seconds since it was written, ``None`` when it is missing.
        """
        path = self.cache_file.path()
        try:
            modified_s = path.stat().st_mtime
        except FileNotFoundError:
            self.logger.debug("No board cache to date at %s.", path)
            return None
        except OSError as error:
            self.logger.warning("The age of the board cache is unknown: %s.", type(error).__name__)
            return None
        age_s = max(0, int(datetime.now(UTC).timestamp() - modified_s))
        self.logger.debug("The board cache is %d s old.", age_s)
        return age_s

    def _synced(self, config: HarnessConfig, cache: BoardCache) -> Tuple[Optional[BoardCache], List[str]]:
        """Read the board tool and refresh the board cache.

        Args:
            config (HarnessConfig): The harness configuration.
            cache (BoardCache): The current cache.

        Returns:
            Tuple[Optional[BoardCache], List[str]]: The fresh cache, ``None`` when the tool cannot be read, and
                the warnings.
        """
        self.console.line(LineKind.RUNNING, self.SYNC_LINE.format(tool=config.project_management.tool.value))
        adapter = self.adapter
        if adapter is None:
            try:
                adapter = AdapterLookup().project_tool(config, BoardColumn().mapping(config))
            except SERegistryError as error:
                self.logger.warning("The board tool cannot be built: %s.", type(error).__name__)
                return None, [error.cause]
        fresh = BoardSync(adapter, self.cache_file).sync(cache)
        self.logger.info("Synced the board: %s.", "read" if fresh else "not read")
        return fresh, []

    def _git_host(self, config: HarnessConfig, plain_git: bool) -> Tuple[Optional[GitHostAdapter], List[str]]:
        """Give the Git host adapter the links are read from.

        Args:
            config (HarnessConfig): The harness configuration.
            plain_git (bool): Whether the project has no code host.

        Returns:
            Tuple[Optional[GitHostAdapter], List[str]]: The adapter, ``None`` when there is none, and the warnings.
        """
        if self.host is not None or plain_git:
            self.logger.debug("No Git host adapter to build.")
            return self.host, []
        try:
            host = AdapterLookup().git_host(config)
        except SERegistryError as error:
            self.logger.warning("The Git host cannot be built: %s.", type(error).__name__)
            return None, [error.cause]
        self.logger.debug("Built the Git host adapter.")
        return host, []

    def _claims(self) -> ClaimRegister:
        """Read the claims of the tickets.

        Returns:
            ClaimRegister: The register, empty when the claims file cannot be read.
        """
        try:
            register = ClaimFile(self.root).read()
        except SEClaimError as error:
            self.logger.warning("The claims are not shown: %s.", type(error).__name__)
            return ClaimRegister()
        self.logger.debug("Read %d claims.", len(register.claims))
        return register

    ############################
    # Publicly Exposed Methods #
    ############################

    def entry(
        self,
        subcommand: Optional[str],
        leave: Callable[[int], None],
        sync: bool,
        phase: Optional[str],
        as_json: bool,
    ) -> None:
        """Show the board when no subcommand is invoked, for the command, which holds no logic.

        Args:
            subcommand (Optional[str]): The subcommand being invoked, ``None`` when there is none.
            leave (Callable[[int], None]): What ends the command with an exit code.
            sync (bool): Whether the board tool is read first.
            phase (Optional[str]): The only phase to show, ``None`` for every phase.
            as_json (bool): Whether the screen is printed as JSON.
        """
        if subcommand is not None:
            self.logger.debug("The subcommand %s runs, the board is not shown.", subcommand)
            return
        code = asyncio.run(self.show(sync, phase, as_json))
        self.logger.info("Showed the board with the exit code %d.", int(code))
        leave(int(code))

    async def screen(self, sync: bool = False, phase: Optional[str] = None) -> Tuple[ExitCode, Optional[BoardScreen]]:
        """Read and build the board screen, without showing it.

        Args:
            sync (bool): Whether the board tool is read first.
            phase (Optional[str]): The only phase to read, ``None`` for every phase.

        Returns:
            Tuple[ExitCode, Optional[BoardScreen]]: ``SUCCESS`` and the screen, or ``FAILURE`` when the roadmap is
                malformed and ``USAGE`` when the phase is unknown, each with ``None``.

        Raises:
            SEBoardConfigRefused: If the configuration is refused.
            SEBoardModuleOff: If the board module is switched off.

        Notes:
            - Only the sync line and the refusals are printed.
        """
        config = self.harness()
        tool = self._tool_name(config)
        try:
            records = self.outline.records()
        except SEBoardCreationRoadmapMissing:
            self.logger.warning("The roadmap has no phase page, the board is empty.")
            return ExitCode.SUCCESS, BoardScreen(project=config.project.name, tool=tool)
        except SEBoardCreationRoadmapMalformed as error:
            self.logger.warning("The board cannot be shown: %s.", type(error).__name__)
            self.console.line(LineKind.FAILED, self.ERROR_LINE)
            self.console.line(LineKind.INFORMATION, error.cause)
            return ExitCode.FAILURE, None
        cache = BoardCache()
        source = BoardDataSource.FILES
        data_age_s: Optional[int] = None
        tool_unread = False
        warnings: List[str] = []
        if tool is not None:
            cache = self.cache_file.read()
            source = BoardDataSource.CACHE if cache.entries else BoardDataSource.FILES
            data_age_s = self._age_s()
            if sync:
                self.logger.debug("Syncing the board off the event loop.")
                fresh, warnings = await asyncio.to_thread(self._synced, config, cache)
                if fresh is None:
                    tool_unread = True
                else:
                    cache, source, data_age_s = fresh, BoardDataSource.LIVE, None
        done = BoardDoneTickets(self.root, config.git.development_branch)
        record = BoardRunRecord(self.root)
        states = await TicketStateReader(self.root, config, done, record).states(records, cache)
        plain_git = config.git.host is GitHost.PLAIN
        host, host_warnings = self._git_host(config, plain_git)
        links = await TicketLinkReader(self.root, host, plain_git).links(states.ticket_ids())
        phases = BoardScreenBuilder().phases(records, states, links, self._claims(), phase)
        if phase is not None and not phases:
            self.logger.warning("No phase %s in the roadmap.", phase)
            self.console.line(LineKind.REFUSED, self.PHASE_LINE.format(phase=phase))
            return ExitCode.USAGE, None
        rows = {row.id: row for row in self.outline.roadmap.rows()}
        shown = BoardScreen(
            project=config.project.name,
            tool=tool,
            source=source,
            data_age_s=data_age_s,
            tool_unread=tool_unread,
            phases=phases,
            warnings=warnings + host_warnings + links.warnings,
            advice=await BoardAdvice(self.root, config, self.rule, done, record).lines(phases, rows),
        )
        self.logger.debug("Built the board screen with %d phases.", len(phases))
        return ExitCode.SUCCESS, shown

    async def show(self, sync: bool = False, phase: Optional[str] = None, as_json: bool = False) -> ExitCode:
        """Show the board.

        Args:
            sync (bool): Whether the board tool is read first.
            phase (Optional[str]): The only phase to show, ``None`` for every phase.
            as_json (bool): Whether the screen is printed as JSON.

        Returns:
            ExitCode: ``SUCCESS``, ``FAILURE`` when the roadmap is malformed, ``USAGE`` when the phase is unknown.

        Raises:
            SEBoardConfigRefused: If the configuration is refused.
            SEBoardModuleOff: If the board module is switched off.
        """
        code, shown = await self.screen(sync, phase)
        if shown is None:
            self.logger.debug("No board screen to show.")
            return code
        if as_json:
            self.console.write(json.dumps(shown.model_dump(mode="json", by_alias=True), indent=2, sort_keys=True))
        else:
            BoardScreenView(self.console).display(shown)
        self.logger.info("Showed %d phases of the board.", len(shown.phases))
        return code

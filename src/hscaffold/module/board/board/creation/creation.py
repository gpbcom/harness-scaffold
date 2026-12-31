from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, NoReturn, Optional, Union

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, LinkKind, PmCapability
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
)
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.register import BoardRegister
from hscaffold.module.board.board.exception import SEBoardCreationToolFailed, SEBoardCreationToolRefused
from hscaffold.module.board.board.file.file import BoardFile
from hscaffold.module.board.board.outline.outline import BoardOutline
from hscaffold.module.board.flow import BoardFlow


class BoardCreation(BoardFlow):
    """Create the board of the project from its roadmap, and record it (UC-F6-01, BR-F6-05).

    Attributes:
        NO_TOOL_LINE (ClassVar[str]): The line printed when no project-management tool is set.
        DRY_RUN_LINE (ClassVar[str]): The line printed for a dry run.
        CREATED_LINE (ClassVar[str]): The line printed when the run is done.
        UPDATED_LINE (ClassVar[str]): The line printed when items were updated.
        DRY_RUN_UPDATE_LINE (ClassVar[str]): The line printed for a dry run that would update items.
        BOARD_LINE (ClassVar[str]): The line that gives the address of the board.
        CREDENTIALS_ACTION (ClassVar[str]): What to do when the tool refuses the credential.
        PLURALS (ClassVar[Dict[BoardItemKind, str]]): The plural of each kind, for the dry run line.
        dry_run (bool): Whether nothing is written.
        adapter (Optional[ProjectToolAdapter]): The tool adapter, built from the configuration when ``None``.
        outline (BoardOutline): The roadmap read as records.
        board_file (BoardFile): The tracked board file.
        created (int): The items created by the run.
        existing (int): The items that were already registered.
        linked (int): The links made by the run.
        updated (int): The registered items updated by the run.
        logger (Logger): The logger of the flow.

    Notes:
        - **The register is written after each item**, so a failed run resumes where it stopped.
        - A blocked-by link is made when the second of its two items is created, so a prerequisite created later in
          the run, or by a later run, is linked too.
        - A registered item is updated when its page changes its title, parent or prerequisites. Its labels and
          assignee are left as they are, and **an item whose page left the roadmap is never deleted or closed**.
        - No credential is printed, logged or written, and no card is moved.
    """

    NO_TOOL_LINE: ClassVar[str] = "No project-management tool is set: the roadmap stays in files only."
    DRY_RUN_LINE: ClassVar[str] = (
        "Dry run: {phases} phases, {epics} epics and {tickets} tickets would be created, and nothing was written."
    )
    CREATED_LINE: ClassVar[str] = "Created {created} items, {existing} already there, {linked} links made."
    UPDATED_LINE: ClassVar[str] = "Updated {updated} items whose roadmap pages changed."
    DRY_RUN_UPDATE_LINE: ClassVar[str] = "Dry run: {updated} items would be updated, and nothing was written."
    BOARD_LINE: ClassVar[str] = "Board: {url}"
    CREDENTIALS_ACTION: ClassVar[str] = "Set the credential of {adapter} with hscaffold credentials set."
    PLURALS: ClassVar[Dict[BoardItemKind, str]] = {
        BoardItemKind.PHASE: "phases",
        BoardItemKind.EPIC: "epics",
        BoardItemKind.TICKET: "tickets",
    }

    def __init__(
        self,
        root: Path,
        dry_run: bool = False,
        console: Optional[TerminalConsole] = None,
        adapter: Optional[ProjectToolAdapter] = None,
        outline: Optional[BoardOutline] = None,
        board_file: Optional[BoardFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            dry_run (bool): Write nothing.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            adapter (Optional[ProjectToolAdapter]): The tool adapter, built from the configuration when ``None``.
            outline (Optional[BoardOutline]): The roadmap outline, a new one when ``None``.
            board_file (Optional[BoardFile]): The board file, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.dry_run = dry_run
        self.adapter = adapter
        self.outline = outline if outline else BoardOutline(root)
        self.board_file = board_file if board_file else BoardFile(root)
        self.created = 0
        self.existing = 0
        self.linked = 0
        self.updated = 0
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _fail(self, adapter: ProjectToolAdapter, error: SEProjectToolError) -> NoReturn:
        """Log and raise the error of a tool that failed midway.

        Args:
            adapter (ProjectToolAdapter): The tool.
            error (SEProjectToolError): The failure.

        Raises:
            SEBoardCreationToolFailed: Always, from ``error``.
        """
        self.logger.error("The %s tool failed on %s (%s).", adapter.ID, error.operation, type(error).__name__)
        raise SEBoardCreationToolFailed(
            f"The tool {adapter.ID} failed on {error.operation}: {error.cause}",
            "Run the command again: the items already created are kept.",
        ) from error

    def _warn(self, degradation: Degradation) -> None:
        """Print and log a degraded operation.

        Args:
            degradation (Degradation): What the tool could not do.
        """
        self.logger.warning(
            "The %s tool degraded %s: %s", degradation.adapter, degradation.operation, degradation.reason
        )
        text = f"{degradation.operation}: {degradation.reason} Instead: {degradation.instead}"
        self.console.line(LineKind.WARNING, text)

    def _body(self, record: BoardRecord) -> str:
        """Build the plain text body of an item.

        Args:
            record (BoardRecord): The record.

        Returns:
            str: The body, with no credential.
        """
        self.logger.debug("Building the body of %s.", record.roadmap_id)
        lines = [f"Roadmap {record.kind.value} {record.roadmap_id}: {record.title}"]
        if record.parent:
            lines.append(f"Parent: {record.parent}")
        if record.blocked_by:
            lines.append(f"Blocked by: {', '.join(record.blocked_by)}")
        return "\n".join(lines)

    def _changed(self, register: BoardRegister, records: List[BoardRecord]) -> List[BoardRecord]:
        """List the registered records whose pages changed.

        Args:
            register (BoardRegister): The register.
            records (List[BoardRecord]): The records of the roadmap.

        Returns:
            List[BoardRecord]: The roadmap records whose title, parent or prerequisites differ from the registered ones.
        """
        changed: List[BoardRecord] = []
        for record in records:
            registered = register.find(record.roadmap_id)
            if registered is None:
                continue
            seen = (registered.title, registered.parent, registered.blocked_by)
            if (record.title, record.parent, record.blocked_by) != seen:
                changed.append(record)
        self.logger.debug("Found %d changed records.", len(changed))
        return changed

    def _preview(self, missing: List[BoardRecord], changed: List[BoardRecord]) -> None:
        """Print what a dry run would create and update.

        Args:
            missing (List[BoardRecord]): The records not on the board.
            changed (List[BoardRecord]): The registered records whose pages changed.
        """
        counts = {kind: 0 for kind in self.PLURALS}
        for record in missing:
            counts[record.kind] += 1
        self.logger.debug("A dry run would create %d items.", len(missing))
        text = self.DRY_RUN_LINE.format(
            phases=counts[BoardItemKind.PHASE],
            epics=counts[BoardItemKind.EPIC],
            tickets=counts[BoardItemKind.TICKET],
        )
        self.console.line(LineKind.INFORMATION, text)
        if changed:
            self.logger.debug("A dry run would update %d items.", len(changed))
            self.console.line(LineKind.INFORMATION, self.DRY_RUN_UPDATE_LINE.format(updated=len(changed)))

    async def _link(
        self, adapter: ProjectToolAdapter, kind: LinkKind, from_id: Optional[str], to_id: Optional[str]
    ) -> None:
        """Link two items and count the link.

        Args:
            adapter (ProjectToolAdapter): The tool.
            kind (LinkKind): The kind of link.
            from_id (Optional[str]): The tool id of the item the link starts from.
            to_id (Optional[str]): The tool id of the item it points to.
        """
        if from_id is None or to_id is None:
            self.logger.debug("A %s link is skipped as an end has no tool id.", kind.value)
            return
        outcome = await adapter.link(kind, from_id, to_id)
        if isinstance(outcome, Degradation):
            self._warn(outcome)
            return
        self.linked += 1
        self.logger.debug("Linked %s to %s as %s.", from_id, to_id, kind.value)

    async def _create(
        self, adapter: ProjectToolAdapter, register: BoardRegister, record: BoardRecord
    ) -> Union[BoardRegister, SEProjectToolError]:
        """Create one item and its links, and add it to the register.

        Args:
            adapter (ProjectToolAdapter): The tool.
            register (BoardRegister): The register so far.
            record (BoardRecord): The record to create.

        Returns:
            Union[BoardRegister, SEProjectToolError]: The register with the item, or the failure that stopped it.
        """
        milestones = PmCapability.MILESTONES in adapter.CAPABILITIES
        milestone = record.milestone if milestones else None
        try:
            if milestones and record.kind == BoardItemKind.PHASE:
                degraded = await adapter.ensure_milestone(record.roadmap_id)
                if degraded is not None:
                    self._warn(degraded)
            title = f"{record.roadmap_id} {record.title}"
            item = await adapter.create_item(record.kind, record.roadmap_id, title, self._body(record), [], milestone)
            if isinstance(item, Degradation):
                return SEProjectToolRefusedError(item.adapter, item.operation, item.reason, item.instead)
            if record.parent:
                parent = register.find(record.parent)
                await self._link(adapter, LinkKind.PARENT, item.tool_id, parent.tool_id if parent else None)
            for prerequisite in record.blocked_by:
                blocker = register.find(prerequisite)
                if blocker is not None:
                    await self._link(adapter, LinkKind.BLOCKED_BY, item.tool_id, blocker.tool_id)
            for waiting in register.items:
                if record.roadmap_id in waiting.blocked_by:
                    await self._link(adapter, LinkKind.BLOCKED_BY, waiting.tool_id, item.tool_id)
        except SEProjectToolError as error:
            return error
        added = register.added(record.model_copy(update={"tool_id": item.tool_id, "url": item.url}))
        self.board_file.write(added)
        self.created += 1
        self.logger.info("Created %s as %s.", record.roadmap_id, item.tool_id)
        return added

    async def _update(
        self, adapter: ProjectToolAdapter, register: BoardRegister, record: BoardRecord
    ) -> Union[BoardRegister, SEProjectToolError]:
        """Update one registered item and link its new prerequisites.

        Args:
            adapter (ProjectToolAdapter): The tool.
            register (BoardRegister): The register so far.
            record (BoardRecord): The changed roadmap record, already registered.

        Returns:
            Union[BoardRegister, SEProjectToolError]: The register with the new record, unchanged when the tool
            degraded, or the failure that stopped it.

        Notes:
            - The links are made before the register is written, so a failed link is made again by the next run.
        """
        registered = register.find(record.roadmap_id)
        if registered is None or registered.tool_id is None:
            self.logger.debug("%s is not registered, so it is not updated.", record.roadmap_id)
            return register
        try:
            title = f"{record.roadmap_id} {record.title}"
            item = await adapter.update_item(registered.tool_id, title, self._body(record), [])
            if isinstance(item, Degradation):
                self._warn(item)
                return register
            for prerequisite in record.blocked_by:
                blocker = register.find(prerequisite)
                if prerequisite not in registered.blocked_by and blocker is not None:
                    await self._link(adapter, LinkKind.BLOCKED_BY, registered.tool_id, blocker.tool_id)
        except SEProjectToolError as error:
            return error
        replaced = register.replaced(record.model_copy(update={"tool_id": registered.tool_id, "url": registered.url}))
        self.board_file.write(replaced)
        self.updated += 1
        self.logger.info("Updated %s as %s.", record.roadmap_id, registered.tool_id)
        return replaced

    ############################
    # Publicly Exposed Methods #
    ############################

    async def create(self) -> ExitCode:
        """Create the board items the board lacks and update those whose pages changed.

        Returns:
            ExitCode: ``SUCCESS``.

        Raises:
            SEBoardConfigRefused: If ``harness.yaml`` cannot be used.
            SEBoardModuleOff: If the board module is off.
            SEBoardCreationToolRefused: If the tool refuses the credential.
            SEBoardCreationToolFailed: If the tool fails midway.
            SEBoardCreationRoadmapMissing: If the roadmap has no phase page.
            SEBoardCreationRoadmapMalformed: If the roadmap is malformed.
            SEBoardCreationFileInvalid: If the board file cannot be read.
            SEBoardCreationFileUnwritable: If the board file cannot be written.
        """
        config = self.harness()
        match config.project_management.tool:
            case ProjectManagementTool.NONE:
                self.logger.info("No project-management tool is set.")
                self.console.line(LineKind.INFORMATION, self.NO_TOOL_LINE)
                return ExitCode.SUCCESS
            case _:
                pass
        if self.adapter is None:
            self.adapter = AdapterLookup().project_tool(config)
        adapter = self.adapter
        try:
            await adapter.check_access()
        except SEProjectToolUnauthorizedError as error:
            self.logger.error("The %s tool refused the credential.", adapter.ID)
            raise SEBoardCreationToolRefused(
                f"The tool {adapter.ID} refused the credential.",
                self.CREDENTIALS_ACTION.format(adapter=adapter.ID),
            ) from error
        except SEProjectToolError as error:
            self._fail(adapter, error)
        records = self.outline.records()
        register = self.board_file.read()
        missing = [record for record in records if register.find(record.roadmap_id) is None]
        self.existing = len(records) - len(missing)
        if self.dry_run:
            self._preview(missing, self._changed(register, records))
            return ExitCode.SUCCESS
        try:
            started = await adapter.ensure_project()
        except SEProjectToolError as error:
            self._fail(adapter, error)
        if isinstance(started, Degradation):
            self._warn(started)
        for record in missing:
            outcome = await self._create(adapter, register, record)
            if isinstance(outcome, SEProjectToolError):
                self._fail(adapter, outcome)
            register = outcome
        for record in self._changed(register, records):
            outcome = await self._update(adapter, register, record)
            if isinstance(outcome, SEProjectToolError):
                self._fail(adapter, outcome)
            register = outcome
        url = adapter.board_url()
        self.board_file.write(register.located(url))
        self.logger.info("Created %d items, %d already there, %d updated.", self.created, self.existing, self.updated)
        counts = {"created": self.created, "existing": self.existing, "linked": self.linked}
        self.console.line(LineKind.DONE, self.CREATED_LINE.format(**counts))
        if self.updated:
            self.console.line(LineKind.DONE, self.UPDATED_LINE.format(updated=self.updated))
        if url is not None:
            self.console.line(LineKind.INFORMATION, self.BOARD_LINE.format(url=url))
        return ExitCode.SUCCESS

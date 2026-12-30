from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Set

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.release.definition.status.status import ReleaseStatus
from hscaffold.module.board.board.exception import SEBoardCreationRoadmapMalformed, SEBoardCreationRoadmapMissing
from hscaffold.module.board.board.outline.outline import BoardOutline
from hscaffold.module.board.move.cache.cache import BoardCacheFile
from hscaffold.module.board.release.definition.check.check import ReleaseDefinitionCheck
from hscaffold.module.board.release.definition.page.page import ReleasePageFile
from hscaffold.module.board.release.definition.state.state import ReleaseStateReader
from hscaffold.module.board.release.definition.step.step import ReleaseSteps
from hscaffold.module.board.release.history.history import ReleaseHistory
from hscaffold.module.ticket.start.rule.done.done import DoneTickets


class ReleaseListing:
    """The flow behind ``hscaffold release --list``, which starts nothing (UC-F6-10, BR-F6-10, D62).

    Attributes:
        NONE_DEFINED (ClassVar[str]): The sentence printed when the project has no releases page.
        LINE (ClassVar[str]): The line printed for a release.
        LEFT (ClassVar[str]): The line of a pending release, with the tickets left.
        FAIL_LINE (ClassVar[str]): The line printed for a refusal of the page.
        REFUSED (ClassVar[str]): The sentence printed after the refusals.
        root (Path): The project root.
        config (HarnessConfig): The validated ``harness.yaml``.
        console (TerminalConsole): The console everything is printed through.
        logger (Logger): The logger of the listing.

    Notes:
        - **It reads local data only**: it never confirms, tags, pushes or calls the Git host.
        - The state of a release is computed at each listing and never stored.
    """

    NONE_DEFINED: ClassVar[str] = "No release is defined: {path} does not exist."
    LINE: ClassVar[str] = "{version}  {name}  {step}  {artefacts}  {state}"
    LEFT: ClassVar[str] = "{line}  left: {tickets}"
    FAIL_LINE: ClassVar[str] = "FAIL  {page}  line {line}  {message}"
    REFUSED: ClassVar[str] = "The page {path} defines no release until it is fixed."

    def __init__(
        self, root: Path, config: HarnessConfig, console: TerminalConsole, logger: Optional[Logger] = None
    ) -> None:
        """Create the listing.

        Args:
            root (Path): The project root.
            config (HarnessConfig): The validated ``harness.yaml``.
            console (TerminalConsole): The console to print through.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.config = config
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _records(self) -> List[BoardRecord]:
        """Read the records of the roadmap.

        Returns:
            List[BoardRecord]: The records, none when the roadmap is missing or malformed.
        """
        try:
            return BoardOutline(self.root).records()
        except (SEBoardCreationRoadmapMissing, SEBoardCreationRoadmapMalformed) as error:
            self.logger.warning("No ID of the roadmap is known: %s.", type(error).__name__)
            return []

    def _closed(self, records: Sequence[BoardRecord]) -> Set[str]:
        """List the roadmap IDs that the board cache marks closed.

        Args:
            records (Sequence[BoardRecord]): The records of the roadmap.

        Returns:
            Set[str]: The closed IDs.
        """
        cache = BoardCacheFile(self.root).read()
        closed = {record.roadmap_id for record in records if cache.is_closed(record.roadmap_id)}
        self.logger.debug("%d roadmap IDs are closed.", len(closed))
        return closed

    def _write_status(self, status: ReleaseStatus) -> None:
        """Print the line of one release.

        Args:
            status (ReleaseStatus): The release and its state.
        """
        definition = status.definition
        line = self.LINE.format(
            version=definition.version,
            name=definition.name,
            step=", ".join(definition.step),
            artefacts=", ".join(definition.artefacts) or "all",
            state=status.state.value,
        )
        if status.left:
            line = self.LEFT.format(line=line, tickets=", ".join(status.left))
        self.console.write(line)
        self.logger.debug("Listed the release %s.", definition.version)

    async def _tags(self) -> List[str]:
        """Read the version tags.

        Returns:
            List[str]: The tag names, none when Git cannot give them.
        """
        try:
            return await ReleaseHistory(self.root).tags()
        except SEGitError as error:
            self.logger.warning("No tag is known: %s.", type(error).__name__)
            return []

    ############################
    # Publicly Exposed Methods #
    ############################

    async def show(self) -> ExitCode:
        """List the releases the roadmap defines, with their state.

        Returns:
            ExitCode: ``FAILURE`` when the page is refused, else ``SUCCESS``.

        Raises:
            SEReleaseDefinitionPageUnreadable: If the page cannot be read.
        """
        page = ReleasePageFile(self.root, self.config)
        if not page.exists():
            self.console.write(self.NONE_DEFINED.format(path=page.relative()))
            self.logger.info("No release is defined.")
            return ExitCode.SUCCESS
        rows = page.rows()
        records = self._records()
        tags = await self._tags()
        steps = ReleaseSteps(records)
        artefacts = self.config.release.artefact_names() if self.config.release else []
        check = ReleaseDefinitionCheck(steps, artefacts, tags)
        findings = check.findings(page.relative(), rows)
        if findings:
            for finding in findings:
                self.console.write(self.FAIL_LINE.format(page=finding.page, line=finding.line, message=finding.message))
            self.console.write(self.REFUSED.format(path=page.relative()))
            self.logger.info("Listed %d refusals of the releases page.", len(findings))
            return ExitCode.FAILURE
        merged = await DoneTickets(self.root, self.config.git.development_branch).merged()
        reader = ReleaseStateReader(steps, tags, merged, self._closed(records))
        statuses = reader.states(check.definitions(rows or []))
        for status in statuses:
            self._write_status(status)
        self.logger.info("Listed %d releases.", len(statuses))
        return ExitCode.SUCCESS

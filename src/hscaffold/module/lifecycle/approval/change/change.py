from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.module.lifecycle.approval.change.change import RequiredChange
from hscaffold.model.module.lifecycle.approval.change.set.set import RequiredChangeSet
from hscaffold.model.module.lifecycle.change.change import FileChange
from hscaffold.model.module.lifecycle.change.enums import ChangeKind
from hscaffold.model.module.lifecycle.preview.preview import ChangePreview
from hscaffold.module.lifecycle.approval.approval import WriteApproval
from hscaffold.module.lifecycle.approval.repository.repository import OwnRepositoryGuard
from hscaffold.module.lifecycle.upgrade.preview.preview import UpgradePreview


class ChangeSetApproval:
    """Preview, confirm and write the change set a new rule or a new pack calls for.

    Attributes:
        WRITE_QUESTION (ClassVar[str]): The question asked before the write.
        root (Path): The project root the files are written in.
        engine_version (str): The engine version written in the manifest.
        command (str): The name of the command, written in the screen and the unattended line.
        assume_yes (bool): Whether ``--yes`` was given.
        dry_run (bool): Whether the change set is only shown.
        console (TerminalConsole): The console everything is printed through.
        approval (WriteApproval): The person's approval of the write (D49).
        guard (OwnRepositoryGuard): The guard of the engine's own repository (BR-F3-09).
        screen (UpgradePreview): The screen of the preview.
        logger (Logger): Logger instance.

    Notes:
        - **Nothing is written before the person confirms.**
        - **The logs hold counts and paths, never the content of a file.**
    """

    WRITE_QUESTION: ClassVar[str] = "Write the change set?"

    def __init__(
        self,
        root: Path,
        engine_version: str,
        command: str,
        assume_yes: bool = False,
        dry_run: bool = False,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the approval.

        Args:
            root (Path): The project root the files are written in.
            engine_version (str): The engine version written in the manifest.
            command (str): The name of the command.
            assume_yes (bool): Whether ``--yes`` was given.
            dry_run (bool): Whether the change set is only shown.
            console (Optional[TerminalConsole]): The console, a new one by default.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.root = root
        self.engine_version = engine_version
        self.command = command
        self.assume_yes = assume_yes
        self.dry_run = dry_run
        self.console = console if console else TerminalConsole()
        self.approval = WriteApproval(self.console, assume_yes)
        self.guard = OwnRepositoryGuard()
        self.screen = UpgradePreview(command, self.console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _kind_of(self, required: RequiredChange) -> ChangeKind:
        """Compare a required file with the file on disk.

        Args:
            required (RequiredChange): The required change.

        Returns:
            ChangeKind: ``ADDED`` when absent, ``CHANGED`` when the bytes differ, else ``UNCHANGED``.
        """
        target = self.root / required.file.path
        if not target.is_file():
            kind = ChangeKind.ADDED
        elif target.read_bytes() != required.content.encode("utf-8"):
            kind = ChangeKind.CHANGED
        else:
            kind = ChangeKind.UNCHANGED
        self.logger.debug("The file %s is %s.", required.file.path, kind.value)
        return kind

    ############################
    # Publicly Exposed Methods #
    ############################

    def preview(self, changes: RequiredChangeSet) -> ChangePreview:
        """Build the preview of a change set, reading only.

        Args:
            changes (RequiredChangeSet): The change set.

        Returns:
            ChangePreview: One change per listed file, sorted by path.
        """
        listed: List[FileChange] = []
        by_path = {required.file.path: required for required in changes.changes}
        for path in changes.paths:
            required = by_path[path]
            listed.append(
                FileChange(
                    path=required.file.path,
                    kind=self._kind_of(required),
                    reason=f"{required.summary} ({required.caller_kind.value} {required.caller})",
                )
            )
        self.logger.debug("Built a preview of %d files.", len(listed))
        return ChangePreview(
            scope=AiToolScope.PROJECT,
            manifest=f"{ManifestFile.FOLDER_NAME}/{ManifestFile.FILE_NAME}",
            engine_to=self.engine_version,
            changes=listed,
        )

    async def apply(self, changes: RequiredChangeSet) -> ExitCode:
        """Show the change set and write it once the person confirms.

        Args:
            changes (RequiredChangeSet): The change set.

        Returns:
            ExitCode: ``SUCCESS`` when written, declined, shown only or up to date, ``FAILURE`` with no terminal.

        Raises:
            SELifecycleDogfoodingOff: If the root is the engine's own repository with dogfooding off.
            SEGenerationFileUnwritable: If a file cannot be written.
        """
        await self.guard.check(self.root)
        preview = self.preview(changes)
        self.screen.display(preview)
        if self.dry_run or preview.is_up_to_date:
            self.logger.info("Nothing to write for %s: dry run or up to date.", self.command)
            return ExitCode.SUCCESS
        answer = self.approval.confirm(self.WRITE_QUESTION)
        stop = self.approval.settle(answer, self.command)
        if stop is not None:
            return stop
        pending = {change.path for change in preview.pending}
        files: List[Tuple[ManagedFile, bytes]] = [
            (required.file, required.content.encode("utf-8"))
            for required in changes.changes
            if required.file.path in pending
        ]
        Generation(self.root, AiToolScope.PROJECT, self.engine_version).generate(files)
        self.console.line(LineKind.DONE, f"Written: {len(files)} files. Manifest updated.")
        self.logger.info("Wrote %d files of %s.", len(files), self.command)
        return ExitCode.SUCCESS

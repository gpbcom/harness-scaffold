from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.generation.scan.scan import SafetyScan
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.engine.managed.manifest.entry.entry import ManifestEntry
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.engine.managed.safety.scan.question.question import SafetyScanQuestion
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.approval.approval import WriteApproval
from hscaffold.module.lifecycle.approval.repository.repository import OwnRepositoryGuard
from hscaffold.module.lifecycle.flow import LifecycleFlow
from hscaffold.module.lifecycle.own.entry.entry import OwnedEntry
from hscaffold.module.lifecycle.own.exception import SEOwnNotInstalled, SEOwnPathMissing, SEOwnPathNotOwned
from hscaffold.module.lifecycle.own.folder.folder import ToolFolderSet


class OwnFlow(LifecycleFlow):
    """Mark a file of an AI tool's folder team-owned, or take it out of the manifest, at project scope.

    Attributes:
        COMMAND (ClassVar[str]): The name of the command.
        ADD_QUESTION (ClassVar[str]): The question asked before a file is marked.
        REMOVE_QUESTION (ClassVar[str]): The question asked before an entry is taken out.
        ADD_LINE (ClassVar[str]): The manifest change of an addition.
        REMOVE_LINE (ClassVar[str]): The manifest change of a removal.
        UNCHANGED (ClassVar[str]): The line of a file already marked with the same content.
        NO_TERMINAL (ClassVar[str]): The line of a run with no terminal to confirm.
        lookup (Optional[AdapterLookup]): The lookup of the adapters, a new one when ``None``.
        logger (Logger): The logger of the flow.

    Notes:
        - **Nothing is written without the person's confirmation** (D49): there is no ``--yes`` here.
        - **Neither operation changes the file itself**, only the manifest.
        - The findings of the safety scan are shown and never answered: they do not refuse the addition.
    """

    COMMAND: ClassVar[str] = "own"
    ADD_QUESTION: ClassVar[str] = "Mark {path} team-owned?"
    REMOVE_QUESTION: ClassVar[str] = "Take {path} out of the manifest? The file stays."
    ADD_LINE: ClassVar[str] = "+ team-owned  {path}  {kind}"
    REMOVE_LINE: ClassVar[str] = "- team-owned  {path}"
    UNCHANGED: ClassVar[str] = "{path} is already team-owned."
    NO_TERMINAL: ClassVar[str] = "Nothing written: no terminal to confirm. Run hscaffold own in a terminal."

    def __init__(
        self,
        roots: ScopeRoots,
        lookup: Optional[AdapterLookup] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The root folder of each scope.
            lookup (Optional[AdapterLookup]): The lookup of the adapters, a new one when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, AiToolScope.PROJECT, console)
        self.lookup = lookup
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _installed_manifest(self) -> Manifest:
        """Read the manifest of the project.

        Returns:
            Manifest: The manifest.

        Raises:
            SEOwnNotInstalled: When the project has no manifest.
        """
        manifest = self._read_manifest(self.roots.project)
        if manifest is None:
            self.logger.error("The project has no manifest.")
            raise SEOwnNotInstalled(
                f"No harness is installed in {self.roots.project}: there is no {self._manifest_location()}.",
                "Run hscaffold init first.",
            )
        self.logger.debug("Read the manifest of the project.")
        return manifest

    def _content(self, path: str) -> bytes:
        """Read the bytes of a file of the project.

        Args:
            path (str): The normalised path.

        Returns:
            bytes: The content of the file.

        Raises:
            SEOwnPathMissing: When there is no readable file at the path.
        """
        target = self.roots.project / path
        if not target.is_file():
            self.logger.error("There is no file at %s.", path)
            raise SEOwnPathMissing(f"There is no file at {path}.", "Give the path of a file of the project.")
        try:
            content = target.read_bytes()
        except OSError as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SEOwnPathMissing(f"Cannot read the file {path}.", "Check that you may read it.") from error
        self.logger.debug("Read %s.", path)
        return content

    def _show_findings(self, path: str, content: bytes) -> None:
        """Print the question of every finding of the safety scan.

        Args:
            path (str): The normalised path.
            content (bytes): The bytes of the file.
        """
        scan = SafetyScan(self.console)
        findings = scan.scan(path, content.decode("utf-8", errors="replace"))
        for finding in findings:
            scan.display(SafetyScanQuestion(finding=finding))
        self.logger.info("Showed %d findings of %s.", len(findings), path)

    def _save(self, manifest: Manifest, files: List[ManifestEntry]) -> None:
        """Write the manifest of the project with new entries.

        Args:
            manifest (Manifest): The manifest read.
            files (List[ManifestEntry]): The entries to write.
        """
        file = ManifestFile()
        file.save(manifest.model_copy(update={"files": files}), file.location(self.roots.project))
        self.logger.info("Saved the manifest with %d entries.", len(files))

    def _refusal(self, question: str) -> Optional[ExitCode]:
        """Ask before writing, and give the exit code of a run that must write nothing.

        Args:
            question (str): The question to ask.

        Returns:
            Optional[ExitCode]: ``FAILURE`` with no terminal, ``SUCCESS`` when declined, ``None`` when approved.

        Notes:
            - ``WriteApproval.settle`` is not used: its unattended line names a ``--yes`` that ``own`` does not have.
        """
        approval = WriteApproval(self.console, False)
        answer = approval.confirm(question)
        match answer:
            case ConfirmAnswer.UNATTENDED:
                self.logger.warning("Nothing written: no terminal.")
                self.console.line(LineKind.WARNING, self.NO_TERMINAL)
                return ExitCode.FAILURE
            case ConfirmAnswer.NO:
                self.logger.info("Nothing written: declined.")
                self.console.line(LineKind.INFORMATION, approval.DECLINED)
                return ExitCode.SUCCESS
            case _:
                self.logger.debug("The write goes ahead.")
                return None

    ############################
    # Publicly Exposed Methods #
    ############################

    async def add(self, path: str) -> ExitCode:
        """Mark a file team-owned once the person confirms.

        Args:
            path (str): The path of the file, relative to the project.

        Returns:
            ExitCode: ``FAILURE`` when there is no terminal to confirm, otherwise ``SUCCESS``.

        Raises:
            SEOwnError: When there is no manifest or the path cannot be marked.
            SELifecycleConfigRefused: When ``harness.yaml`` cannot be used.
            SELifecycleDogfoodingOff: If the project is the engine's own repository with dogfooding off.
        """
        await OwnRepositoryGuard().check(self.roots.project)
        config = self._load_config()
        manifest = self._installed_manifest()
        tool_folders = ToolFolderSet(self.lookup)
        folders = tool_folders.folders(config, AiToolScope.PROJECT)
        exceptions = tool_folders.exceptions(config, AiToolScope.PROJECT)
        owned = OwnedEntry()
        path = owned.normalise(path)
        owned.check(path, manifest, folders, exceptions)
        content = self._content(path)
        entry = owned.build(path, content, folders)
        current = manifest.entry(path)
        if current is not None and current.hash == entry.hash:
            self.console.text(self.UNCHANGED.format(path=path))
            self.logger.info("%s is already team-owned.", path)
            return ExitCode.SUCCESS
        self._show_findings(path, content)
        self.console.text(self.ADD_LINE.format(path=path, kind=entry.kind.value))
        stop = self._refusal(self.ADD_QUESTION.format(path=path))
        if stop is not None:
            return stop
        self._save(manifest, [item for item in manifest.files if item.path != path] + [entry])
        self.logger.info("Marked %s team-owned.", path)
        return ExitCode.SUCCESS

    async def remove(self, path: str) -> ExitCode:
        """Take a team-owned entry out of the manifest once the person confirms, leaving the file.

        Args:
            path (str): The path of the file, relative to the project.

        Returns:
            ExitCode: ``FAILURE`` when there is no terminal to confirm, otherwise ``SUCCESS``.

        Raises:
            SEOwnError: When there is no manifest or the path is not team-owned.
            SELifecycleDogfoodingOff: If the project is the engine's own repository with dogfooding off.
        """
        await OwnRepositoryGuard().check(self.roots.project)
        manifest = self._installed_manifest()
        path = OwnedEntry().normalise(path)
        entry = manifest.entry(path)
        if entry is None or not entry.is_team_owned:
            self.logger.error("The path %s is not team-owned.", path)
            raise SEOwnPathNotOwned(f"The path {path} is not team-owned.", "Give the path of a team-owned file.")
        self.console.text(self.REMOVE_LINE.format(path=path))
        stop = self._refusal(self.REMOVE_QUESTION.format(path=path))
        if stop is not None:
            return stop
        self._save(manifest, [item for item in manifest.files if item.path != path])
        self.logger.info("Took %s out of the manifest.", path)
        return ExitCode.SUCCESS

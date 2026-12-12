from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Iterable, List, Optional, Tuple

# First-party imports
from hscaffold.exceptions.enums import ExitCode
from hscaffold.managed.generations.generation import Generation
from hscaffold.managed.overrides.override_folder import OverrideFolder
from hscaffold.managed.templates.template import TemplateRenderer
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.lifecycle.changes.change import FileChange
from hscaffold.models.lifecycle.changes.enums import ChangeKind
from hscaffold.models.lifecycle.previews.preview import ChangePreview
from hscaffold.models.lifecycle.roots.roots import ScopeRoots
from hscaffold.models.managed.enums import ManagedFileKind
from hscaffold.models.managed.managed_files.managed_file import ManagedFile
from hscaffold.models.managed.manifests.manifest import Manifest
from hscaffold.models.managed.overrides.override_report import OverrideReport
from hscaffold.models.specs.spec_templates.enums import SpecTemplateKind
from hscaffold.modules.lifecycle.backups.backup_folder import BackupFolder
from hscaffold.modules.lifecycle.lifecycle import LifecycleFlow
from hscaffold.modules.lifecycle.previews.preview_screen import PreviewScreen
from hscaffold.modules.lifecycle.upgrades.upgrade_diff import UpgradeDiff
from hscaffold.modules.specs.exceptions import SESpecFolderForeignFile, SESpecFolderInvalid, SESpecModuleOff
from hscaffold.modules.specs.templates.sections.template_section_check import TemplateSectionCheck
from hscaffold.modules.specs.templates.template_set import SpecTemplateSet
from hscaffold.terminal.consoles.console import TerminalConsole
from hscaffold.terminal.prompts.enums import ConfirmAnswer
from hscaffold.terminal.prompts.prompt_confirm import ConfirmPrompt
from hscaffold.terminal.themes.enums import LineKind


class SpecFolder(LifecycleFlow):
    """The specifications folder: scan it, render it and create it, the flow behind ``hscaffold spec init``.

    Attributes:
        COMMAND (ClassVar[str]): The name of the command.
        DEFAULT_FOLDER (ClassVar[str]): The folder of the specifications, relative to the project root.
        MODULE_KEY (ClassVar[str]): The key of ``harness.yaml`` that switches the module on.
        OVERRIDE_REASON (ClassVar[str]): The reason shown for a file whose content comes from an override.
        WRITE_QUESTION (ClassVar[str]): The question that asks to write the folder.
        REPLACE_QUESTION (ClassVar[str]): The question that asks to replace a file edited by hand.
        DECLINED (ClassVar[str]): The sentence printed when the person declines.
        NEXT_STEP (ClassVar[str]): The sentence that says what to do next.
        SPEC_SUFFIXES (ClassVar[Tuple[str, ...]]): The lower-case suffixes of a specification file.
        TOOL (ClassVar[str]): The tool recorded as the owner of every managed file.
        root (Path): The project root.
        engine_version (str): The version of the running engine.
        folder (str): The specifications folder relative to the root, with ``/`` separators.
        assume_yes (bool): Whether to write without asking.
        template_set (SpecTemplateSet): The templates to render.
        section_check (TemplateSectionCheck): The check of an overriding page template.
        logger (Logger): Logger instance.

    Notes:
        - **A file edited by hand is never overwritten unless the person confirms that file**, and a backup is saved.
        - **No content of a file is logged**, only paths and counts.
        - A second run on the same input changes nothing.
    """

    COMMAND: ClassVar[str] = "spec init"
    DEFAULT_FOLDER: ClassVar[str] = "docs/specs"
    MODULE_KEY: ClassVar[str] = "modules.specs"
    OVERRIDE_REASON: ClassVar[str] = "override"
    WRITE_QUESTION: ClassVar[str] = "Write the specifications folder?"
    REPLACE_QUESTION: ClassVar[str] = "Replace {path}? A backup is saved to .hscaffold/backups/."
    DECLINED: ClassVar[str] = "Nothing written."
    NEXT_STEP: ClassVar[str] = "Next: hscaffold spec new, to create a page."
    SPEC_SUFFIXES: ClassVar[Tuple[str, ...]] = (".md",)
    TOOL: ClassVar[str] = "hscaffold"

    def __init__(
        self,
        roots: ScopeRoots,
        engine_version: str,
        folder: Optional[str] = None,
        assume_yes: bool = False,
        template_set: Optional[SpecTemplateSet] = None,
        section_check: Optional[TemplateSectionCheck] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The root folder of each scope, the project one is used.
            engine_version (str): The version of the running engine.
            folder (Optional[str]): The specifications folder, ``DEFAULT_FOLDER`` when ``None``.
            assume_yes (bool): Whether to write without asking.
            template_set (Optional[SpecTemplateSet]): The templates, a new set when ``None``.
            section_check (Optional[TemplateSectionCheck]): The section check, a new one when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, AiToolScope.PROJECT, console)
        self.logger = logger if logger else getLogger(__name__)
        self.root = roots.project
        self.engine_version = engine_version
        self.folder = folder if folder is not None else self.DEFAULT_FOLDER
        self.assume_yes = assume_yes
        self.template_set = template_set if template_set else SpecTemplateSet()
        self.section_check = section_check if section_check else TemplateSectionCheck()

    ############################
    # Internal Helpers Methods #
    ############################

    def _normalised_folder(self, folder: str) -> str:
        """Read the folder the person gave and refuse one outside the project.

        Args:
            folder (str): The folder as given.

        Returns:
            str: The folder with ``/`` separators and no trailing ``/``.

        Raises:
            SESpecFolderInvalid: When the folder is empty, absolute or holds a ``.`` or ``..`` segment.
        """
        text = folder.replace("\\", "/")
        if text.endswith("/"):
            text = text.rstrip("/") or "/"
        segments = text.split("/")
        if (
            not text.strip()
            or text.startswith("/")
            or re.match(r"^[A-Za-z]:", text)
            or "." in segments
            or ".." in segments
        ):
            self.logger.error("The specifications folder %r is not usable.", folder)
            raise SESpecFolderInvalid(
                f"Invalid folder: {folder!r}.",
                "Give a folder below the project root, such as docs/specs.",
            )
        self.logger.debug("Using the specifications folder %s.", text)
        return text

    def _mark_overrides(self, preview: ChangePreview, applied: Iterable[str]) -> ChangePreview:
        """Give the reason ``OVERRIDE_REASON`` to every added or changed file that an override replaced.

        Args:
            preview (ChangePreview): The preview of the folder.
            applied (Iterable[str]): The paths whose content comes from an override.

        Returns:
            ChangePreview: The preview with the reasons set.
        """
        overridden = set(applied)
        marked: List[FileChange] = []
        for change in preview.changes:
            if change.kind in (ChangeKind.ADDED, ChangeKind.CHANGED) and change.path in overridden:
                change = change.model_copy(update={"reason": self.OVERRIDE_REASON})
            marked.append(change)
        self.logger.debug("Marked the overrides of %d paths.", len(overridden))
        return preview.model_copy(update={"changes": marked})

    def _restricted(self, manifest: Optional[Manifest], rendered: Iterable[str]) -> Optional[Manifest]:
        """Keep the manifest entries of the rendered paths, so that other managed files are never touched.

        Args:
            manifest (Optional[Manifest]): The manifest read, if any.
            rendered (Iterable[str]): The paths this run renders.

        Returns:
            Optional[Manifest]: The restricted manifest, ``None`` without a manifest.
        """
        if manifest is None:
            return None
        known = set(rendered)
        kept = [entry for entry in manifest.files if entry.path in known]
        self.logger.debug("Kept %d manifest entries of %d.", len(kept), len(manifest.files))
        return manifest.model_copy(update={"files": kept})

    def _replaced(self, preview: ChangePreview) -> List[str]:
        """Ask which drifted files the person wants to replace.

        Args:
            preview (ChangePreview): The preview of the folder.

        Returns:
            List[str]: The drifted paths the person chose to replace, none with ``assume_yes``.
        """
        replaced: List[str] = []
        if self.assume_yes:
            return replaced
        for change in preview.drifted:
            if change.reason != UpgradeDiff.EDITED_BY_HAND:
                continue
            question = self.REPLACE_QUESTION.format(path=change.path)
            if ConfirmPrompt(self.console, question, self.YES_OPTION, default=False).ask() == ConfirmAnswer.YES:
                replaced.append(change.path)
        self.logger.debug("The person chose to replace %d files.", len(replaced))
        return replaced

    def _confirmed(self) -> ConfirmAnswer:
        """Ask whether to write the folder.

        Returns:
            ConfirmAnswer: ``YES`` with ``assume_yes``, else the answer, ``UNATTENDED`` without a terminal.
        """
        if self.assume_yes:
            self.logger.debug("Writing without a question.")
            return ConfirmAnswer.YES
        return ConfirmPrompt(self.console, self.WRITE_QUESTION, self.YES_OPTION, default=False).ask()

    ############################
    # Publicly Exposed Methods #
    ############################

    def first_foreign(self, managed: Iterable[str]) -> Optional[str]:
        """Return the first file of the folder that is neither managed nor Markdown.

        Args:
            managed (Iterable[str]): The paths relative to the root, with ``/``, of the manifest and of this run.

        Returns:
            Optional[str]: The folder itself when it is a file, else the first foreign path in sort order, or ``None``.
        """
        base = self.root / self.folder
        self.logger.debug("Scanning %s for foreign files.", self.folder)
        if base.is_file():
            self.logger.info("The folder %s is a file.", self.folder)
            return self.folder
        if not base.is_dir():
            return None
        known = set(managed)
        paths = sorted(path.relative_to(self.root).as_posix() for path in base.rglob("*") if path.is_file())
        for relative in paths:
            if relative not in known and Path(relative).suffix.lower() not in self.SPEC_SUFFIXES:
                self.logger.info("Found the foreign file %s.", relative)
                return relative
        return None

    def check(self, managed: Iterable[str]) -> None:
        """Refuse the folder when it holds a file that is not a specification.

        Args:
            managed (Iterable[str]): The paths relative to the root, with ``/``, of the manifest and of this run.

        Raises:
            SESpecFolderForeignFile: When the folder holds a foreign file.
        """
        foreign = self.first_foreign(managed)
        if foreign is not None:
            self.logger.error("The specifications folder holds the foreign file %s.", foreign)
            raise SESpecFolderForeignFile(
                f"The file {foreign} is not a specification.",
                "Pick another folder with --folder, or empty this one.",
            )

    def render(self, config: HarnessConfig) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]:
        """Render every template of the set and merge the project's overrides.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]: Each managed file with its final content, sorted
                by path, and the report of the merge, its orphans limited to the folder.

        Raises:
            SESpecTemplateSetUnreadable: When the template set cannot be read.
            SETemplateNotFound: When a template is missing.
            SETemplateVariableMissing: When a template variable has no value.
            SETemplateVariableInvalid: When a template variable is invalid.
            SEOverrideInvalid: When an override cannot be merged.
            SESpecTemplateNoSection: When an overriding page template has no section.
            SESpecTemplateSectionRemoved: When an overriding page template lacks a required section.
        """
        entries = self.template_set.entries()
        renderer = TemplateRenderer(self.template_set.templates())
        texts: Dict[str, str] = {}
        for entry in entries:
            path = f"{self.folder}/{entry.target}"
            texts[path] = renderer.render(entry.id, config).text
            self.logger.debug("Rendered %s.", path)
        report = OverrideFolder(self.root).merge_all(texts)
        files: List[Tuple[ManagedFile, bytes]] = []
        for entry in entries:
            path = f"{self.folder}/{entry.target}"
            source = f"{OverrideFolder.DEFAULT_FOLDER}/{path}"
            if path in report.applied and entry.kind == SpecTemplateKind.PAGE:
                self.section_check.check(entry, report.merged[path], source)
            override = source if path in report.applied else None
            managed = ManagedFile(
                path=path, tool=self.TOOL, kind=ManagedFileKind.SKELETON, template=entry.id, override=override
            )
            files.append((managed, report.merged[path].encode("utf-8")))
        files.sort(key=lambda item: item[0].path)
        kept = [orphan for orphan in report.orphans if orphan.startswith(f"{self.folder}/")]
        self.logger.info("Rendered %d files for %s.", len(files), self.folder)
        return files, report.model_copy(update={"orphans": kept})

    def init(self) -> ExitCode:
        """Create the specifications folder: render, preview, confirm and write, recording the manifest.

        Returns:
            ExitCode: ``FAILURE`` when a file edited by hand was left unwritten, else ``SUCCESS``.

        Raises:
            SELifecycleConfigRefused: When ``harness.yaml`` cannot be used.
            SESpecModuleOff: When ``modules.specs`` is false.
            SESpecFolderInvalid: When the folder is not a folder below the project root.
            SELifecycleManifestUnreadable: When the manifest cannot be read.
            SESpecFolderForeignFile: When the folder holds a file that is not a specification.
            SELifecycleBackupFailed: When a backup cannot be saved.
            SEGenerationFileUnwritable: When a file cannot be written.
        """
        config = self._load_config()
        if not config.modules.specs:
            self.logger.error("The module %s is off.", self.MODULE_KEY)
            raise SESpecModuleOff(
                f"The module {self.MODULE_KEY} is false in {self.CONFIG_FILE}.",
                f"Set {self.MODULE_KEY} to true in {self.CONFIG_FILE}.",
            )
        self.folder = self._normalised_folder(self.folder)
        manifest = self._read_manifest(self.root)
        files, report = self.render(config)
        rendered = [file.path for file, _ in files]
        self.check([*(entry.path for entry in manifest.files), *rendered] if manifest else rendered)
        restricted = self._restricted(manifest, rendered)
        diff = UpgradeDiff(self.root).compare(AiToolScope.PROJECT, files, report, restricted, self.engine_version)
        preview = self._mark_overrides(diff, report.applied)
        PreviewScreen(self.COMMAND, self.console).display(preview)
        if preview.is_up_to_date:
            self.logger.info("The specifications folder %s is up to date.", self.folder)
            return ExitCode.SUCCESS
        replaced = self._replaced(preview)
        match self._confirmed():
            case ConfirmAnswer.NO:
                self.console.line(LineKind.INFORMATION, self.DECLINED)
                return ExitCode.SUCCESS
            case ConfirmAnswer.YES | ConfirmAnswer.UNATTENDED:
                self.logger.debug("Writing the specifications folder.")
        kinds = {change.path: change.kind for change in preview.changes}
        if replaced:
            BackupFolder(self.root).save(replaced, self._backup_stamp())
        writable = (ChangeKind.ADDED, ChangeKind.CHANGED, ChangeKind.UNCHANGED)
        batch = [(file, content) for file, content in files if kinds[file.path] in writable or file.path in replaced]
        Generation(self.root, AiToolScope.PROJECT, self.engine_version).generate(batch)
        written = [file.path for file, _ in batch if kinds[file.path] != ChangeKind.UNCHANGED]
        for path in written:
            self.console.line(LineKind.DONE, path)
        self.console.line(LineKind.INFORMATION, self.NEXT_STEP)
        skipped = len(preview.drifted) - len(replaced)
        self.logger.info("Wrote %d files, skipped %d.", len(written), skipped)
        return ExitCode.FAILURE if skipped > 0 else ExitCode.SUCCESS

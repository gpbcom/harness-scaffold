from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.company.company import CompanyLevelFile
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception import SEException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.digest.digest import FolderDigest
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.core.config.company.company import CompanyConfig
from hscaffold.model.core.config.company.reference.reference import CompanyReference
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.extension.registry.source.preview.preview import PackPreview
from hscaffold.model.module.lifecycle.company.change.change import CompanyChange
from hscaffold.module.lifecycle.company.exception import (
    SECompanyError,
    SECompanyNoPreviousError,
    SECompanyNotExtendedError,
)
from hscaffold.module.lifecycle.company.pin.pin import CompanyPins


class CompanyUpdate:
    """Move a project to a newer company configuration, or back to the previous one (REQ-T01-13).

    Attributes:
        CONFIG_FILE (ClassVar[str]): The name of the configuration file of the project.
        ANSWER_FROM (ClassVar[str]): What answers the confirmation.
        root (Path): The project root.
        console (TerminalConsole): The console the changes are shown and confirmed through.
        config_file (HarnessConfigFile): The reader and writer of ``harness.yaml``.
        levels (CompanyLevelFile): The reader of the company configurations.
        source (PackSource): What previews and installs the configuration.
        pins (CompanyPins): What installs the company's pins.
        digest (FolderDigest): What lists the files of an overrides folder.
        logger (Logger): Logger instance.

    Notes:
        - **Nothing is written before the person confirms.**
        - **No URL and no configuration value is logged or shown as a change**, only key and file names.
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    ANSWER_FROM: ClassVar[str] = "an answer in an interactive terminal"

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        config_file: Optional[HarnessConfigFile] = None,
        levels: Optional[CompanyLevelFile] = None,
        source: Optional[PackSource] = None,
        pins: Optional[CompanyPins] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the update, reading nothing.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console, a new one when ``None``.
            config_file (Optional[HarnessConfigFile]): The reader of ``harness.yaml``, a new one when ``None``.
            levels (Optional[CompanyLevelFile]): The reader of company configurations, a new one when ``None``.
            source (Optional[PackSource]): What previews and installs, a new one on the root when ``None``.
            pins (Optional[CompanyPins]): What installs the company's pins, a new one on the source when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.root = root
        self.console = console if console else TerminalConsole()
        self.config_file = config_file if config_file else HarnessConfigFile()
        self.levels = levels if levels else CompanyLevelFile(root)
        self.source = source if source else PackSource(root)
        self.pins = pins if pins else CompanyPins(root, source=self.source)
        self.digest = FolderDigest()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _data(self) -> JsonValue:
        """Read the project's ``harness.yaml`` without its company level.

        Returns:
            JsonValue: The parsed data.

        Raises:
            SEHarnessFileError: When the file cannot be read or parsed (raised by the reader).
        """
        return self.config_file.read_data(self.root / self.CONFIG_FILE)

    def _reference(self) -> CompanyReference:
        """Read what the project extends.

        Returns:
            CompanyReference: The company URL and the version.

        Raises:
            SECompanyNotExtendedError: When ``harness.yaml`` has no ``extends``.
            SEInvalidCompanyReferenceException: When ``extends`` is invalid.
        """
        data = self._data()
        text = data.get("extends") if isinstance(data, dict) else None
        if text is None:
            self.logger.error("The project extends no company configuration.")
            raise SECompanyNotExtendedError(
                f"The {self.CONFIG_FILE} of the project has no extends.",
                "Add extends with the Git URL and the version of the shared configuration.",
            )
        return CompanyReference.model_validate(text)

    def _company_pin(self) -> Optional[PackPin]:
        """Find the company pin of the project's lock.

        Returns:
            Optional[PackPin]: The pin, or ``None``.

        Raises:
            SEPackSourceLockError: When the lock is invalid (raised by its reader).
        """
        packs = self.source.lock.read(self.root).packs
        self.logger.debug("Looking for the company pin of the lock.")
        return next((pin for pin in packs if pin.kind == PackKind.COMPANY), None)

    def _override_files(self, folder: Path) -> List[str]:
        """List the override targets of a company folder.

        Args:
            folder (Path): The folder of the company configuration.

        Returns:
            List[str]: The POSIX targets, ``[]`` without an overrides folder.

        Raises:
            SEFolderDigestError: When the folder holds a link (raised by the digest).
        """
        overrides = folder / CompanyConfig.OVERRIDES_FOLDER
        if not overrides.is_dir():
            self.logger.debug("No overrides folder.")
            return []
        return self.digest.files(overrides)

    def _changed_files(self, current: Path, offered: Path) -> List[str]:
        """List the override targets added, changed or removed between two company folders.

        Args:
            current (Path): The folder of the pinned configuration.
            offered (Path): The folder of the offered configuration.

        Returns:
            List[str]: The sorted targets.

        Raises:
            SECompanyError: When an override file cannot be read.
            SEFolderDigestError: When a folder holds a link (raised by the digest).
        """
        before = set(self._override_files(current))
        after = set(self._override_files(offered))
        folder = CompanyConfig.OVERRIDES_FOLDER
        try:
            changed = {
                target
                for target in before & after
                if (current / folder / target).read_bytes() != (offered / folder / target).read_bytes()
            }
        except OSError as error:
            self.logger.error("Cannot compare the overrides: %s.", type(error).__name__)
            raise SECompanyError(
                "Cannot read an override of the company configuration.",
                "Check that you may read the pack store, then try again.",
            ) from error
        self.logger.debug("Compared the overrides.")
        return sorted(changed | (before ^ after))

    def _changed_keys(self, current: JsonValue, offered: JsonValue, prefix: str) -> List[str]:
        """List the dotted key paths whose value differs between two resolved configurations.

        Args:
            current (JsonValue): The value now.
            offered (JsonValue): The value offered.
            prefix (str): The dotted path of the values, empty at the root.

        Returns:
            List[str]: The paths of the differing leaves, a list being one leaf.
        """
        if current == offered:
            return []
        if not isinstance(current, dict) and not isinstance(offered, dict):
            return [prefix]
        before = current if isinstance(current, dict) else {}
        after = offered if isinstance(offered, dict) else {}
        paths = [
            path
            for key in sorted(set(before) | set(after))
            for path in self._changed_keys(before.get(key), after.get(key), f"{prefix}.{key}" if prefix else str(key))
        ]
        self.logger.debug("Compared the keys below %r.", prefix)
        return paths if paths else [prefix]

    def _show(self, change: CompanyChange) -> None:
        """Print what an update or a rollback changes.

        Args:
            change (CompanyChange): The changes.
        """
        self.console.text(f"Company configuration {change.source}: {change.current} to {change.offered}")
        if change.empty:
            self.console.text("No resolved key and no override file changes.")
        for key in change.keys:
            self.console.text(f"  key  {key}")
        for file in change.files:
            self.console.text(f"  file  {file}")
        self.logger.info("Showed %d changed keys and %d changed files.", len(change.keys), len(change.files))

    def _show_written(self, pin: PackPin, installed: List[PackPin]) -> None:
        """Say what was written and how it reaches the project.

        Args:
            pin (PackPin): The company pin installed.
            installed (List[PackPin]): The other packs installed.
        """
        folders = ", ".join(
            self.source.store.folder(entry.kind, entry.name).relative_to(self.root).as_posix()
            for entry in [pin, *installed]
        )
        self.console.line(
            LineKind.DONE,
            f"The change reaches the project through a pull request with {self.CONFIG_FILE}, "
            f"{self.source.lock.FILE_NAME} and {folders}.",
        )
        self.logger.info("Wrote the company configuration %s at %s.", pin.name, pin.version)

    def _refuse_renamed(self, preview: PackPreview) -> None:
        """Refuse a configuration whose name is not the pinned one, which would leave two company pins.

        Args:
            preview (PackPreview): The preview.

        Raises:
            SECompanyError: When the lock pins a company of another name.
        """
        pinned = self._company_pin()
        if pinned is not None and pinned.name != preview.pin.name:
            self.logger.error("The offered configuration has another name than the pinned one.")
            raise SECompanyError(
                f"The configuration is now named {preview.pin.name}, but {pinned.name} is pinned.",
                f"Remove the pin of {pinned.name}, then try again.",
            )
        self.logger.debug("The configuration keeps its name.")

    async def _previous(self) -> PackPreview:
        """Preview the previous version of the company pin.

        Returns:
            PackPreview: The preview.

        Raises:
            SECompanyNotExtendedError: When ``harness.yaml`` has no ``extends``.
            SECompanyNoPreviousError: When the pin records no previous version.
            SEPackSourceError: When the version cannot be fetched (raised by the source).
        """
        reference = self._reference()
        pin = self._company_pin()
        if pin is None or pin.previous is None:
            self.logger.error("The company pin has no previous version.")
            raise SECompanyNoPreviousError(
                f"The {self.source.lock.FILE_NAME} holds no previous company pin.",
                "Run hscaffold company update to move to a newer version.",
            )
        return await self.source.preview(PackKind.COMPANY, reference.url, pin.previous)

    async def _apply(self, preview: PackPreview) -> ExitCode:
        """Show the changes of a preview, ask to confirm and write them.

        Args:
            preview (PackPreview): The preview, whose checkout is removed in every case.

        Returns:
            ExitCode: ``SUCCESS`` once written, ``CANCELLED`` without a confirmation.

        Raises:
            SEException: When the configuration cannot be compared, installed or written.

        Notes:
            - The company's pins are installed before the configuration, so a refused pin changes nothing.
        """
        written = False
        try:
            self._refuse_renamed(preview)
            self._show(self.changes(preview))
            answer = ConfirmPrompt(self.console, "Apply these changes?", self.ANSWER_FROM, default=False).ask()
            if answer != ConfirmAnswer.YES:
                self.logger.info("The update was not confirmed.")
                self.console.line(LineKind.INFORMATION, "Nothing was written.")
                return ExitCode.CANCELLED
            installed = await self.pins.install(preview.checkout)
            try:
                pin = self.source.install(preview)
            except SEException:
                self.logger.error("The configuration failed, so its new pins are removed.")
                self.pins.remove(installed)
                raise
            written = True
        finally:
            if not written:
                self.source.discard(preview)
        text = CompanyReference(url=pin.source, version=pin.version).text
        self.config_file.write_keys({"extends": text}, self.root / self.CONFIG_FILE)
        self._show_written(pin, installed)
        return ExitCode.SUCCESS

    ############################
    # Publicly Exposed Methods #
    ############################

    def changes(self, preview: PackPreview) -> CompanyChange:
        """Compare the pinned company configuration with a previewed one.

        Args:
            preview (PackPreview): The preview of the offered configuration.

        Returns:
            CompanyChange: The resolved keys and the override files that change.

        Raises:
            SECompanyNotExtendedError: When ``harness.yaml`` has no ``extends``.
            SECompanyLevelError: When a company configuration cannot be read or applied to the project.
        """
        reference = self._reference()
        pinned = self.levels.read(reference)
        offered_text = CompanyReference(url=reference.url, version=preview.pin.version).text
        offered = self.levels.parse(preview.checkout, offered_text, preview.pin.name)
        data = self._data()
        before = self.config_file.resolve(data, pinned).model_dump(mode="json", exclude_none=True)
        after = self.config_file.resolve(data, offered).model_dump(mode="json", exclude_none=True)
        before.pop("extends", None)
        after.pop("extends", None)
        keys = self._changed_keys(before, after, "")
        files = self._changed_files(self.levels.folder(pinned.name), preview.checkout)
        self.logger.debug("Compared the company configurations.")
        return CompanyChange(
            source=reference.url, current=reference.version, offered=preview.pin.version, keys=keys, files=files
        )

    async def newer(self) -> Optional[PackPreview]:
        """Preview the newest signed version of the company configuration that fits the engine.

        Returns:
            Optional[PackPreview]: The preview, or ``None`` when that version is the pinned one.

        Raises:
            SECompanyNotExtendedError: When ``harness.yaml`` has no ``extends``.
            SEPackSourceError: When the source cannot be read (raised by the source).
        """
        reference = self._reference()
        preview = await self.source.preview(PackKind.COMPANY, reference.url, None)
        if preview.pin.version == reference.version:
            self.source.discard(preview)
            self.logger.debug("The company configuration is up to date.")
            return None
        self.logger.info("Found the company version %s.", preview.pin.version)
        return preview

    async def update(self, rollback: bool = False) -> ExitCode:
        """Show and, once confirmed, apply a newer company configuration or the previous one.

        Args:
            rollback (bool): Whether to go back to the previous pin.

        Returns:
            ExitCode: ``SUCCESS``, ``CANCELLED`` without a confirmation, or the code of the refusal shown.
        """
        try:
            preview = await self._previous() if rollback else await self.newer()
            if preview is None:
                self.logger.info("Nothing to update.")
                self.console.line(LineKind.DONE, "The company configuration is up to date.")
                return ExitCode.SUCCESS
            return await self._apply(preview)
        except SEException as error:
            self.logger.warning("The company configuration is not updated: %s.", type(error).__name__)
            self.console.line(LineKind.FAILED, error.cause)
            self.console.line(LineKind.NEXT_STEP, error.action)
            return error.exit_code

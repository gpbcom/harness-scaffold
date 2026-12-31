from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.core.terminal.prompt.text import TextPrompt
from hscaffold.extension.registry.source.exception import SEPackSourceError, SEPackSourceWriteError
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.core.config.company.reference.exception import SEInvalidCompanyReferenceException
from hscaffold.model.core.config.company.reference.reference import CompanyReference
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.extension.registry.source.preview.preview import PackPreview
from hscaffold.module.lifecycle.company.pin.pin import CompanyPins


class CompanyChoice:
    """Ask for the company's shared configuration during a setup, and install it (REQ-T01-13).

    Attributes:
        QUESTION (ClassVar[str]): Whether there is a shared configuration.
        URL_PROMPT (ClassVar[str]): The question of its Git URL.
        ANSWER_FROM (ClassVar[str]): What answers the questions without a terminal.
        root (Path): The project root.
        console (TerminalConsole): The console the questions are asked through.
        source (PackSource): What previews, installs and removes the configuration.
        pins (CompanyPins): What installs the company's pins.
        added (List[PackPin]): The company's pins that the last installation added.
        lock_created (bool): Whether the last installation created the project's lock.
        logger (Logger): Logger instance.

    Notes:
        - **Without an interactive terminal, nothing is asked or written.**
        - **No URL is logged.**
    """

    QUESTION: ClassVar[str] = "Does your company have a shared configuration?"
    URL_PROMPT: ClassVar[str] = "Git URL of the shared configuration"
    ANSWER_FROM: ClassVar[str] = "the extends key of harness.yaml"

    def __init__(
        self,
        root: Path,
        console: TerminalConsole,
        source: Optional[PackSource] = None,
        pins: Optional[CompanyPins] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the choice, reading nothing.

        Args:
            root (Path): The project root.
            console (TerminalConsole): The console to ask through.
            source (Optional[PackSource]): What previews and installs, a new one on the root when ``None``.
            pins (Optional[CompanyPins]): What installs the company's pins, a new one on the source when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.root = root
        self.console = console
        self.source = source if source else PackSource(root)
        self.pins = pins if pins else CompanyPins(root, source=self.source)
        self.added: List[PackPin] = []
        self.lock_created = False
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _confirmed(self, preview: PackPreview) -> bool:
        """Show what a preview would install and ask to confirm.

        Args:
            preview (PackPreview): The preview of the configuration.

        Returns:
            bool: ``True`` when the person said yes.

        Raises:
            SETerminalNonInteractiveError: When the input ends before the answer (raised by the prompt).
        """
        licence = preview.pin.licence or PackPreview.NOT_STATED
        self.console.line(
            LineKind.INFORMATION,
            f"{preview.pin.name} {preview.pin.version}, licence {licence}, {len(preview.files)} files.",
        )
        answer = ConfirmPrompt(self.console, "Use this configuration?", self.ANSWER_FROM, default=False).ask()
        self.logger.debug("The preview of the configuration was answered.")
        return answer == ConfirmAnswer.YES

    def _refused(self, error: SEPackSourceError) -> None:
        """Show why the configuration cannot be installed.

        Args:
            error (SEPackSourceError): The refusal of the source.
        """
        self.logger.warning("The company configuration is not installed: %s.", type(error).__name__)
        self.console.line(LineKind.WARNING, f"{error.cause} {error.action}")

    def _delete_lock(self) -> None:
        """Delete the lock that the installation created, once it pins nothing.

        Raises:
            SEPackSourceLockError: When the lock cannot be read (raised by the reader).
            SEPackSourceWriteError: When the lock cannot be deleted.
        """
        if not self.lock_created or self.source.lock.read(self.root).packs:
            self.logger.debug("The lock is kept.")
            return
        path = self.source.lock.location(self.root)
        try:
            path.unlink(missing_ok=True)
        except OSError as error:
            self.logger.error("Cannot delete %s: %s.", path, type(error).__name__)
            raise SEPackSourceWriteError(
                f"Cannot delete the lock {path}.",
                "Check that you may write to the project folder.",
            ) from error
        self.logger.info("Deleted the lock %s.", path)

    async def _install(self, preview: PackPreview) -> PackPin:
        """Install a confirmed configuration and the packs it pins.

        Args:
            preview (PackPreview): The confirmed preview.

        Returns:
            PackPin: The company pin.

        Raises:
            SEPackSourceError: When the configuration or one of its pins cannot be installed.
        """
        self.added = []
        self.lock_created = not self.source.lock.location(self.root).exists()
        pin = self.source.install(preview)
        try:
            self.added = await self.pins.install(self.source.store.folder(pin.kind, pin.name))
        except SEPackSourceError:
            self.logger.error("The company pins failed, so the configuration is removed.")
            self.undo(pin)
            raise
        self.logger.info("Installed the company configuration %s at %s.", pin.name, pin.version)
        return pin

    ############################
    # Publicly Exposed Methods #
    ############################

    def extends(self, pin: PackPin) -> str:
        """Write the ``extends`` text of a company pin.

        Args:
            pin (PackPin): The company pin.

        Returns:
            str: The URL, ``@`` and the version.

        Raises:
            SEInvalidCompanyReferenceException: When the source or the version cannot be a reference.
        """
        return CompanyReference(url=pin.source, version=pin.version).text

    def undo(self, pin: PackPin) -> None:
        """Remove the configuration, its pins and the lock it created, after a cancelled setup.

        Args:
            pin (PackPin): The company pin.

        Raises:
            SEPackSourceError: When a pin cannot be removed or the lock cannot be deleted.
        """
        self.pins.remove(self.added)
        self.added = []
        self.source.remove(PackKind.COMPANY, pin.name)
        self._delete_lock()
        self.logger.info("Removed the company configuration %s.", pin.name)

    async def choose(self) -> Optional[PackPin]:
        """Ask for the shared configuration, preview it and install it once confirmed.

        Returns:
            Optional[PackPin]: The company pin, or ``None`` when none was installed.

        Raises:
            SETerminalNonInteractiveError: When the input ends before an answer (raised by the prompts).
        """
        if not self.console.probe.is_interactive():
            self.logger.info("No terminal, so no company configuration is chosen.")
            return None
        if ConfirmPrompt(self.console, self.QUESTION, self.ANSWER_FROM, default=False).ask() != ConfirmAnswer.YES:
            self.logger.debug("There is no shared configuration.")
            return None
        url = TextPrompt(self.console, self.URL_PROMPT, self.ANSWER_FROM).ask()
        preview: Optional[PackPreview] = None
        pin: Optional[PackPin] = None
        try:
            preview = await self.source.preview(PackKind.COMPANY, url, None)
            self.extends(preview.pin)
            if self._confirmed(preview):
                pin = await self._install(preview)
        except SEPackSourceError as error:
            self._refused(error)
        except SEInvalidCompanyReferenceException as error:
            self.logger.warning("The source cannot be written in extends: %s.", type(error).__name__)
            self.console.line(LineKind.WARNING, f"{error.cause} {error.action}")
        finally:
            if preview is not None and pin is None:
                self.source.discard(preview)
        return pin

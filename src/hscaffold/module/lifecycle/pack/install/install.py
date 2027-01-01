from __future__ import annotations

# Standard library imports
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.engine.managed.generation.scan.pack.pack import PackScan
from hscaffold.extension.registry.source.content.content import PackContentFile
from hscaffold.extension.registry.source.exception import SEPackSourceLockError
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.extension.registry.source.content.content import PackContent
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.extension.registry.source.preview.preview import PackPreview
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.flow import LifecycleFlow


class PackInstall(LifecycleFlow):
    """Add, update and remove a pack of skills, hooks or MCP servers, after the person approved what it brings.

    Attributes:
        COMMAND (ClassVar[str]): The name of the command.
        KINDS (ClassVar[Tuple[PackKind, ...]]): The kinds of pack installed.
        WRITE_QUESTION (ClassVar[str]): The question asked once, before anything is written.
        REMOVE_QUESTION (ClassVar[str]): The question asked once, before a pack is removed.
        NEXT_STEP (ClassVar[str]): What to run once a pack is installed.
        source (PackSource): Fetches, checks, stores and pins the pack.
        content (PackContentFile): Reads the skills, hooks or servers of a pack.
        scan (PackScan): Shows the findings of a pack and asks about each one.
        logger (Logger): The logger of the flow.

    Notes:
        - **Nothing is written before the review of the findings and the confirmation** (BR-F3-08).
        - **``--yes`` confirms the write, but never answers a finding.**
        - The checkout is removed on every path, and **the source is never logged**.
        - The pins are recorded in the lock only, and rendering is left to ``hscaffold upgrade``.
    """

    COMMAND: ClassVar[str] = "pack"
    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)
    WRITE_QUESTION: ClassVar[str] = "Install this pack in the project?"
    REMOVE_QUESTION: ClassVar[str] = "Remove this pack from the project?"
    NEXT_STEP: ClassVar[str] = "Run hscaffold upgrade to render the pack for each AI tool."

    def __init__(
        self,
        root: Path,
        source: Optional[PackSource] = None,
        content: Optional[PackContentFile] = None,
        scan: Optional[PackScan] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            source (Optional[PackSource]): The pack source, a new one when ``None``.
            content (Optional[PackContentFile]): The reader of a pack, a new one when ``None``.
            scan (Optional[PackScan]): The scan of a pack, one on the same console when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(ScopeRoots(project=root, home=Path.home()), console=console)
        self.logger = logger if logger else getLogger(__name__)
        self.source = source if source else PackSource(root)
        self.content = content if content else PackContentFile()
        self.scan = scan if scan else PackScan(self.console)

    ############################
    # Internal Helpers Methods #
    ############################

    def _handled(self, kind: PackKind) -> bool:
        """Tell whether the kind is one this command installs, printing the refusal when it is not.

        Args:
            kind (PackKind): The kind asked.

        Returns:
            bool: ``True`` for a skill, hook or MCP server pack.
        """
        match kind:
            case PackKind.HOOK | PackKind.MCP_SERVER | PackKind.SKILL:
                return True
            case _:
                allowed = ", ".join(item.value for item in self.KINDS)
                self.console.line(LineKind.REFUSED, f"Nothing written. The kind must be one of {allowed}.")
                self.logger.warning("Refused a pack of kind %s.", kind.value)
                return False

    def _answered(self, question: str, assume_yes: bool) -> Optional[ExitCode]:
        """Ask once whether to go on, unless ``--yes`` answered.

        Args:
            question (str): The question.
            assume_yes (bool): Whether the change is approved without a question.

        Returns:
            Optional[ExitCode]: ``None`` to go on, or the exit code that ends the flow.
        """
        if assume_yes:
            self.logger.debug("The change is approved by %s.", self.YES_OPTION)
            return None
        answer = ConfirmPrompt(self.console, question, self.YES_OPTION, default=False).ask()
        match answer:
            case ConfirmAnswer.YES:
                return None
            case ConfirmAnswer.NO:
                self.console.line(LineKind.INFORMATION, "Nothing written.")
                self.logger.info("The person declined the change.")
                return ExitCode.SUCCESS
            case ConfirmAnswer.UNATTENDED:
                self.console.line(LineKind.REFUSED, f"Nothing written. Pass {self.YES_OPTION} to write without asking.")
                self.logger.warning("No terminal to ask, and %s was not given.", self.YES_OPTION)
                return ExitCode.FAILURE

    def _installed(self, pin: PackPin) -> bool:
        """Tell whether the pack is already pinned at this version, with its stored copy intact.

        Args:
            pin (PackPin): The pin previewed.

        Returns:
            bool: ``True`` when installing it would change nothing.
        """
        current = self.source.lock.read(self.roots.project).find(pin.kind, pin.name)
        if current is None:
            self.logger.debug("The pack %s is not pinned yet.", pin.name)
            return False
        same = (current.version, current.source, current.hash) == (pin.version, pin.source, pin.hash)
        store = self.source.store
        intact = store.holds(pin.kind, pin.name) and store.hash_of(store.folder(pin.kind, pin.name)) == current.hash
        self.logger.debug("The pin of %s is the one previewed: %s, stored intact: %s.", pin.name, same, intact)
        return same and intact

    def _runnable(self, content: PackContent) -> bool:
        """Check that the program of every hook is installed, printing the refusal of one that is not.

        Args:
            content (PackContent): The content of the pack.

        Returns:
            bool: ``True`` when every program is found.
        """
        missing = [hook for hook in content.hooks if shutil.which(hook.executable) is None]
        for hook in missing:
            self.console.line(
                LineKind.REFUSED,
                f"Nothing written. The hook {hook.name} runs {hook.executable}, which is not installed.",
            )
        if missing:
            self.logger.warning("%d hooks of the pack run a program that is not installed.", len(missing))
        return not missing

    def _show(self, preview: PackPreview) -> None:
        """Print the preview of the pack.

        Args:
            preview (PackPreview): The preview.
        """
        pin = preview.pin
        self.console.line(
            LineKind.INFORMATION,
            f"Pack {pin.name} of kind {pin.kind.value}, version {pin.version}, signature {pin.signature}.",
        )
        for term in preview.terms():
            self.console.line(LineKind.INFORMATION, term)
        for name in preview.files:
            self.console.line(LineKind.INFORMATION, f"file: {name}")
        self.logger.debug("Showed the preview of %d files.", len(preview.files))

    def _trusted_name(self, pin: PackPin) -> Optional[str]:
        """Ask the person to type the name of an unsigned pack.

        Args:
            pin (PackPin): The pin of the pack.

        Returns:
            Optional[str]: The name to trust, or ``None`` when the person did not type the name of the pack.
        """
        if pin.signed:
            self.logger.debug("The pack %s is signed.", pin.name)
            return pin.name
        typed = self.console.read(f"The pack {pin.name} is unsigned. Type its name to trust it:")
        if typed != pin.name:
            self.console.line(LineKind.REFUSED, f"The name was not typed. The unsigned pack {pin.name} is not added.")
            self.logger.warning("The name of an unsigned pack was not typed.")
            return None
        self.logger.info("The person typed the name of the unsigned pack %s.", pin.name)
        return typed

    def _steps(self, preview: PackPreview, assume_yes: bool) -> ExitCode:
        """Read, check, show and review a previewed pack, then install it once confirmed.

        Args:
            preview (PackPreview): The preview of the pack.
            assume_yes (bool): Whether the write is confirmed without a question.

        Returns:
            ExitCode: The exit code of the command.

        Raises:
            SEPackSourceError: When the pack is invalid or cannot be installed.
            SEMcpServerCredentialRefused: When a server holds a literal credential.
        """
        pin = preview.pin
        if self._installed(pin):
            self.console.line(LineKind.INFORMATION, f"The pack {pin.name} is already at {pin.version}.")
            self.logger.info("The pack %s is already at the version asked.", pin.name)
            return ExitCode.SUCCESS
        content = self.content.read(pin, preview.checkout, preview.files)
        if not self._runnable(content):
            return ExitCode.FAILURE
        self._show(preview)
        if not self.scan.review(content):
            self.logger.info("The findings of the pack %s were not all accepted.", pin.name)
            return ExitCode.SUCCESS if self.console.probe.is_interactive() else ExitCode.FAILURE
        stop = self._answered(self.WRITE_QUESTION, assume_yes)
        if stop is not None:
            return stop
        trusted = self._trusted_name(pin)
        if trusted is None:
            return ExitCode.FAILURE
        self.source.install(preview, trusted)
        self.console.line(LineKind.DONE, f"Installed the {pin.kind.value} pack {pin.name} {pin.version}.")
        self.console.line(LineKind.NEXT_STEP, self.NEXT_STEP)
        self.logger.info("Installed the pack %s.", pin.name)
        return ExitCode.SUCCESS

    def _finish(self, preview: PackPreview, assume_yes: bool) -> ExitCode:
        """Run the steps, then remove the checkout when the installation did not.

        Args:
            preview (PackPreview): The preview of the pack.
            assume_yes (bool): Whether the write is confirmed without a question.

        Returns:
            ExitCode: The exit code of the command.

        Raises:
            SEPackSourceError: When the pack is invalid or cannot be installed.
            SEMcpServerCredentialRefused: When a server holds a literal credential.
        """
        try:
            return self._steps(preview, assume_yes)
        finally:
            if preview.checkout.exists():
                self.source.discard(preview)
                self.logger.debug("Discarded the checkout of the pack %s.", preview.pin.name)

    ############################
    # Publicly Exposed Methods #
    ############################

    def remove(self, kind: PackKind, name: str, assume_yes: bool = False) -> ExitCode:
        """Remove a pinned pack, its pin and its stored folder, once confirmed.

        Args:
            kind (PackKind): The kind of the pack.
            name (str): The name of the pack.
            assume_yes (bool): Whether to remove without asking.

        Returns:
            ExitCode: ``SUCCESS`` when the pack was removed or the person declined, ``FAILURE`` for a refused kind
                or when there was nobody to ask.

        Raises:
            SEPackSourceLockError: When the pack is not pinned.
        """
        if not self._handled(kind):
            return ExitCode.FAILURE
        stop = self._answered(self.REMOVE_QUESTION, assume_yes)
        if stop is not None:
            return stop
        pin = self.source.remove(kind, name)
        self.console.line(LineKind.DONE, f"Removed the {kind.value} pack {pin.name} {pin.version}.")
        self.logger.info("Removed the pack %s.", pin.name)
        return ExitCode.SUCCESS

    async def add(
        self, kind: PackKind, source: str, version: Optional[str] = None, assume_yes: bool = False
    ) -> ExitCode:
        """Add a pack of skills, hooks or MCP servers to the project.

        Args:
            kind (PackKind): The kind of the pack.
            source (str): The Git source of the pack, or its name in an index of ``packs.index``.
            version (Optional[str]): The tag to add, the newest one that fits the engine when ``None``.
            assume_yes (bool): Whether to write without asking, a finding still being asked about.

        Returns:
            ExitCode: ``SUCCESS`` when the pack is installed, declined or already at the version, ``FAILURE`` for a
                refused kind, a missing command or want of an answer.

        Raises:
            SELifecycleConfigRefused: When ``harness.yaml`` cannot be used.
            SEPackSourceError: When the pack cannot be fetched, is invalid or cannot be installed.
            SEMcpServerCredentialRefused: When a server holds a literal credential.
        """
        if not self._handled(kind):
            return ExitCode.FAILURE
        config = self._load_config()
        self.logger.debug("Adding a %s pack, version given: %s.", kind.value, version is not None)
        indexes = config.packs.index if config.packs else []
        preview = await self.source.preview(kind, source, version, indexes)
        return self._finish(preview, assume_yes)

    async def update(
        self, kind: PackKind, name: str, version: Optional[str] = None, assume_yes: bool = False
    ) -> ExitCode:
        """Update a pinned pack from the source of its pin, reviewed again before it replaces the pin.

        Args:
            kind (PackKind): The kind of the pack.
            name (str): The name of the pack.
            version (Optional[str]): The tag to update to, the newest one that fits the engine when ``None``.
            assume_yes (bool): Whether to write without asking, a finding still being asked about.

        Returns:
            ExitCode: ``SUCCESS`` when the pack is updated, declined or already at the version, ``FAILURE`` for a
                refused kind, a missing command, a source that holds another pack or want of an answer.

        Raises:
            SELifecycleConfigRefused: When ``harness.yaml`` cannot be used.
            SEPackSourceLockError: When the pack is not pinned.
            SEPackSourceError: When the pack cannot be fetched, is invalid or cannot be installed.
            SEMcpServerCredentialRefused: When a server holds a literal credential.
        """
        if not self._handled(kind):
            return ExitCode.FAILURE
        config = self._load_config()
        current = self.source.lock.read(self.roots.project).find(kind, name)
        if current is None:
            self.logger.error("The pack %s is not pinned.", name)
            raise SEPackSourceLockError(
                f"The pack {name} of kind {kind.value} is not pinned in the lock.",
                "Add the pack, or name a pinned one.",
            )
        indexes = config.packs.index if config.packs else []
        preview = await self.source.preview(kind, current.source, version, indexes)
        if preview.pin.name != current.name:
            self.source.discard(preview)
            self.console.line(
                LineKind.REFUSED, f"Nothing written. The source of {name} now holds a pack named {preview.pin.name}."
            )
            self.logger.warning("The source of the pack %s holds another pack now.", name)
            return ExitCode.FAILURE
        return self._finish(preview, assume_yes)

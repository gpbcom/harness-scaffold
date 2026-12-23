"""The judge of how fresh the screenshots of the screens are."""

from __future__ import annotations

# Standard library imports
import struct
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.core.config.interface.device.config import DeviceConfig
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.module.spec.freshness.enums import FreshnessCheck, FreshnessProblem, FreshnessStatus
from hscaffold.model.module.spec.freshness.finding.finding import FreshnessFinding
from hscaffold.model.module.spec.mockup.mockup import Mockup
from hscaffold.model.module.spec.screenshot.manifest.manifest import ScreenshotManifest
from hscaffold.model.module.spec.screenshot.screenshot import Screenshot
from hscaffold.module.spec.screenshot.exception import SESpecScreenshotManifestUnreadable
from hscaffold.module.spec.screenshot.manifest.manifest import ScreenshotManifestFile


class ScreenshotFreshness:
    """Judges whether the screenshots of the screens are fresh. It reads only.

    Attributes:
        PNG_SIGNATURE (ClassVar[bytes]): The first bytes of every PNG file.
        NATIVE_MESSAGE (ClassVar[str]): The message of a screenshot of a native interface.
        HINT (ClassVar[str]): The command that redraws the screenshots of one screen.
        MANIFEST_HINT (ClassVar[str]): The command that redraws every screenshot and the manifest.
        root (Path): The root of the repository.
        logger (Logger): The logger of the class.
    """

    PNG_SIGNATURE: ClassVar[bytes] = b"\x89PNG\r\n\x1a\n"
    NATIVE_MESSAGE: ClassVar[str] = "not captured: native toolkit, see Q13"
    HINT: ClassVar[str] = "hscaffold spec gui screenshots --screen {screen}"
    MANIFEST_HINT: ClassVar[str] = "hscaffold spec gui screenshots"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the judge of the screenshots of a repository.

        Args:
            root (Path): The root of the repository.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _manifest(self, path: Path, rel: str) -> Tuple[Optional[ScreenshotManifest], Optional[FreshnessFinding]]:
        """Read the manifest once, or say why it cannot be used.

        Args:
            path (Path): The manifest file.
            rel (str): The manifest file relative to the root.

        Returns:
            Tuple[Optional[ScreenshotManifest], Optional[FreshnessFinding]]: The manifest and ``None``,
            or ``None`` and the finding about the manifest.
        """
        problem = FreshnessProblem.MISSING
        message = f"The manifest {rel} is missing."
        if path.is_file():
            try:
                manifest = ScreenshotManifestFile().read(path)
            except SESpecScreenshotManifestUnreadable:
                problem = FreshnessProblem.UNREADABLE
                message = f"The manifest {rel} cannot be read."
            else:
                self.logger.debug("The manifest %s can be used.", rel)
                return manifest, None
        self.logger.warning("The manifest %s cannot be used: %s.", rel, problem.value)
        finding = FreshnessFinding(
            status=FreshnessStatus.FAIL,
            check=FreshnessCheck.MANIFEST,
            problem=problem,
            path=rel,
            message=message,
            hint=self.MANIFEST_HINT,
        )
        return None, finding

    def _finding(self, shot: Screenshot, problem: FreshnessProblem, message: str) -> FreshnessFinding:
        """Make the finding about one screenshot.

        Args:
            shot (Screenshot): The screenshot.
            problem (FreshnessProblem): What is wrong with it.
            message (str): The finding in words.

        Returns:
            FreshnessFinding: A note for a screenshot that is not captured, a failure with its hint otherwise.
        """
        match problem:
            case FreshnessProblem.NOT_CAPTURED:
                status, hint = FreshnessStatus.NOTE, None
                self.logger.debug("The screenshot %s is not captured.", shot.path)
            case _:
                status, hint = FreshnessStatus.FAIL, self.HINT.format(screen=shot.screen)
                self.logger.warning("The screenshot %s is not fresh: %s.", shot.path, problem.value)
        return FreshnessFinding(
            status=status,
            check=FreshnessCheck.SCREENSHOT,
            problem=problem,
            screen=shot.screen,
            state=shot.state,
            persona=shot.persona,
            device=shot.device,
            theme=shot.theme,
            path=shot.path,
            message=message,
            hint=hint,
        )

    def _judge_one(
        self,
        shot: Screenshot,
        interface: InterfaceConfig,
        manifest: Optional[ScreenshotManifest],
        rel: str,
        stale: Sequence[str],
    ) -> Optional[FreshnessFinding]:
        """Apply to one screenshot the first rule that it breaks.

        Args:
            shot (Screenshot): The screenshot.
            interface (InterfaceConfig): The interface it shows.
            manifest (Optional[ScreenshotManifest]): The manifest, or ``None`` when it cannot be used.
            rel (str): The manifest file relative to the root.
            stale (Sequence[str]): The paths of the stale mock-ups.

        Returns:
            Optional[FreshnessFinding]: The finding, or ``None`` when the screenshot is fresh.
        """
        if self.is_native(interface):
            return self._finding(shot, FreshnessProblem.NOT_CAPTURED, self.NATIVE_MESSAGE)
        path = self.root / shot.path
        if not path.is_file():
            return self._finding(shot, FreshnessProblem.MISSING, f"The screenshot {shot.path} is missing.")
        if shot.mockup in stale:
            message = f"The screenshot {shot.path} is stale: its mock-up {shot.mockup} is stale."
            return self._finding(shot, FreshnessProblem.STALE, message)
        if manifest is None:
            message = f"The screenshot {shot.path} is stale: the manifest {rel} cannot be used."
            return self._finding(shot, FreshnessProblem.STALE, message)
        entry = manifest.entry(shot.path)
        if entry is None or entry.sources != shot.sources:
            message = f"The screenshot {shot.path} is stale: its mock-up or the capture settings changed."
            return self._finding(shot, FreshnessProblem.STALE, message)
        size = self.size(path)
        if size is None:
            return self._finding(shot, FreshnessProblem.UNREADABLE, f"The screenshot {shot.path} is not a PNG file.")
        width, height = size
        if size != (entry.width_px, entry.height_px):
            message = f"The screenshot {shot.path} is {width}x{height} px, not {entry.width_px}x{entry.height_px} px."
            return self._finding(shot, FreshnessProblem.WRONG_SIZE, message)
        self.logger.debug("The screenshot %s is fresh.", shot.path)
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def is_native(self, interface: InterfaceConfig) -> bool:
        """Say whether an interface is drawn by a native toolkit, which cannot be captured.

        Args:
            interface (InterfaceConfig): The interface.

        Returns:
            bool: True for the native engine, and for a desktop interface with no engine.
        """
        match interface.engine:
            case InterfaceEngine.NATIVE:
                native = True
            case None:
                native = interface.kind is InterfaceKind.DESKTOP
            case _:
                native = False
        self.logger.debug("The interface %s is native: %s.", interface.name, native)
        return native

    def size(self, path: Path) -> Optional[Tuple[int, int]]:
        """Read the size of a PNG from its IHDR chunk.

        Args:
            path (Path): The PNG file.

        Returns:
            Optional[Tuple[int, int]]: The width and height in pixels, or ``None`` when it is no readable PNG.
        """
        try:
            with path.open(mode="rb") as stream:
                header = stream.read(24)
        except OSError as error:
            self.logger.warning("The file %s cannot be read: %s.", path, type(error).__name__)
            return None
        if len(header) < 24 or not header.startswith(self.PNG_SIGNATURE):
            self.logger.warning("The file %s is not a PNG file.", path)
            return None
        width, height = struct.unpack(">II", header[16:24])
        self.logger.debug("The file %s is %dx%d px.", path, width, height)
        return width, height

    def missing(self, mockup: Mockup, interface: InterfaceConfig) -> List[FreshnessFinding]:
        """Report the screenshots that a missing mock-up leaves missing, one per theme.

        Args:
            mockup (Mockup): The missing mock-up.
            interface (InterfaceConfig): The interface it shows.

        Returns:
            List[FreshnessFinding]: One finding per theme of the interface, a note when it is native.
        """
        native = self.is_native(interface)
        status = FreshnessStatus.NOTE if native else FreshnessStatus.FAIL
        problem = FreshnessProblem.NOT_CAPTURED if native else FreshnessProblem.MISSING
        findings = [
            FreshnessFinding(
                status=status,
                check=FreshnessCheck.SCREENSHOT,
                problem=problem,
                screen=mockup.screen,
                state=mockup.state,
                persona=mockup.persona,
                device=mockup.device,
                theme=theme,
                message=self.NATIVE_MESSAGE
                if native
                else f"The screenshot of {mockup.path} in the {theme} theme is missing, as its mock-up is.",
                hint=None if native else self.HINT.format(screen=mockup.screen),
            )
            for theme in interface.themes
        ]
        self.logger.info("Reported %d screenshots of the missing mock-up %s.", len(findings), mockup.path)
        return findings

    def judge(
        self,
        targets: Sequence[Tuple[Screenshot, InterfaceConfig, DeviceConfig]],
        manifest: Path,
        stale: Sequence[str],
    ) -> List[FreshnessFinding]:
        """Judge the screenshot targets against their files and the manifest.

        Args:
            targets (Sequence[Tuple[Screenshot, InterfaceConfig, DeviceConfig]]): Each screenshot with its interface
                and device.
            manifest (Path): The absolute path of ``gui-manifest.json``.
            stale (Sequence[str]): The paths of the stale mock-ups.

        Returns:
            List[FreshnessFinding]: The finding about the manifest first, then at most one per target.
        """
        rel = manifest.relative_to(self.root).as_posix()
        recorded, unusable = self._manifest(manifest, rel)
        findings: List[FreshnessFinding] = []
        if unusable is not None and not all(self.is_native(interface) for _, interface, _ in targets):
            findings.append(unusable)
        for shot, interface, _ in targets:
            finding = self._judge_one(shot, interface, recorded, rel, stale)
            if finding is not None:
                findings.append(finding)
        self.logger.info("Judged %d screenshots and found %d findings.", len(targets), len(findings))
        return findings

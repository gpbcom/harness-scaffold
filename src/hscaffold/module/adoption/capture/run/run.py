from __future__ import annotations

# Standard library imports
from collections import Counter
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Type

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.model.extension.adapter.capture.exception import (
    SECaptureError,
    SECaptureRefusedError,
    SECaptureStateNotReachedError,
    SECaptureTargetUnreachableError,
    SECaptureUnavailableError,
    SECaptureUnsupportedInterfaceError,
)
from hscaffold.model.extension.adapter.capture.settings.settings import CaptureSettings
from hscaffold.model.module.adoption.capture.enums import ApplicationShotOutcome
from hscaffold.model.module.adoption.capture.result.result import ApplicationShotResult
from hscaffold.model.module.adoption.capture.shot.shot import ApplicationShot
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.model.module.spec.capture.result.result import CaptureResult
from hscaffold.model.module.spec.screenshot.manifest.entry.entry import ScreenshotEntry
from hscaffold.module.spec.capture.driver.driver import CaptureDriver
from hscaffold.module.spec.capture.factory.factory import CaptureFactory
from hscaffold.module.spec.screenshot.exception import SESpecScreenshotUnwritable
from hscaffold.module.spec.screenshot.file.file import ScreenshotFile
from hscaffold.module.spec.screenshot.manifest.manifest import ScreenshotManifestFile


class ApplicationCaptureRun(AsyncRunnable):
    """Capture the screenshots of a running application, one after the other.

    Attributes:
        STOPPED_CAUSE (ClassVar[str]): The cause of every shot left after a refused page.
        root (Path): The project folder.
        folder (str): The screenshots folder, relative to the project folder.
        shots (List[ApplicationShot]): The shots to take.
        requests (List[CaptureRequest]): One capture request per shot, in the same order.
        base_url (str): The address of the application.
        executable (Optional[str]): The Chromium executable to launch, or ``None``.
        factory (Optional[RunnableFactory[Capture]]): The factory of the capture, or ``None``.
        driver (Optional[Type[Capture]]): The capture driver's class, the default one when ``None``.
        results (List[ApplicationShotResult]): One result per shot, in order, filled by ``run``.
        exit_code (ExitCode): ``SUCCESS`` until ``run`` meets a failed or refused shot.
        capture (Optional[Capture]): The capture, ``None`` until ``initialize``.
        logger (Logger): Logger instance.

    Notes:
        - **Only error types and counts are logged, never a cause or the text of a page.**
        - An unchanged page leaves its PNG and the manifest untouched.
        - The first refused page stops the run.
    """

    STOPPED_CAUSE: ClassVar[str] = "Not captured: the run stopped at a page with real-looking personal data."

    def __init__(
        self,
        root: Path,
        folder: str,
        shots: Sequence[ApplicationShot],
        requests: Sequence[CaptureRequest],
        base_url: str,
        executable: Optional[str] = None,
        factory: Optional[RunnableFactory[Capture]] = None,
        driver: Optional[Type[Capture]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the run.

        Args:
            root (Path): The project folder.
            folder (str): The screenshots folder, relative to the project folder.
            shots (Sequence[ApplicationShot]): The shots to take.
            requests (Sequence[CaptureRequest]): One capture request per shot, its output being the staging file.
            base_url (str): The address of the application.
            executable (Optional[str]): The Chromium executable to launch, or ``None``.
            factory (Optional[RunnableFactory[Capture]]): The factory of the capture, or ``None``.
            driver (Optional[Type[Capture]]): The capture driver's class, the default one when ``None``.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.root = root
        self.folder = folder
        self.shots: List[ApplicationShot] = list(shots)
        self.requests: List[CaptureRequest] = list(requests)
        self.base_url = base_url
        self.executable = executable
        self.factory = factory
        self.driver = driver
        self.results: List[ApplicationShotResult] = []
        self.exit_code = ExitCode.SUCCESS
        self.capture: Optional[Capture] = None

    ############################
    # Internal Helpers Methods #
    ############################

    def _build_capture(self) -> Capture:
        """Build the capture through its factory.

        Returns:
            Capture: A capture not yet initialised, from the given factory or else of the driver.

        Raises:
            SECaptureDriverUnknownError: When no driver is given and no installed package registers the default one.
            SECaptureDriverUnloadableError: When no driver is given and the default one cannot be loaded.
        """
        if self.factory is not None:
            self.logger.debug("Building the capture with the given factory.")
            return self.factory.create()
        self.logger.debug("Building the capture of the driver.")
        driver = self.driver if self.driver else CaptureDriver().resolve(CaptureDriver.DEFAULT)
        settings = CaptureSettings(executable=self.executable, base_url=self.base_url)
        return CaptureFactory(driver, self.requests, settings).create()

    def _result(
        self, shot: ApplicationShot, outcome: ApplicationShotOutcome, cause: Optional[str] = None
    ) -> ApplicationShotResult:
        """Build the result of one shot.

        Args:
            shot (ApplicationShot): The shot.
            outcome (ApplicationShotOutcome): What the run did.
            cause (Optional[str]): Why the shot is not taken.

        Returns:
            ApplicationShotResult: The result.
        """
        self.logger.debug("A shot has the outcome %s.", outcome.value)
        return ApplicationShotResult(
            path=shot.path,
            screen=shot.screen,
            route=shot.route,
            state=shot.state,
            account=shot.account,
            device=shot.device,
            theme=shot.theme,
            outcome=outcome,
            cause=cause,
        )

    def _missed(
        self, shot: ApplicationShot, outcome: ApplicationShotOutcome, cause: str, error_type: str
    ) -> ApplicationShotResult:
        """Build the result of a shot not taken and warn about it.

        Args:
            shot (ApplicationShot): The shot.
            outcome (ApplicationShotOutcome): Why it is not taken.
            cause (str): The cause, which is never logged.
            error_type (str): The name of the error type behind it.

        Returns:
            ApplicationShotResult: The result.

        Notes:
            - A failed or refused shot makes the exit code ``FAILURE``.
        """
        self.logger.warning("A shot is not taken: %s.", error_type)
        match outcome:
            case ApplicationShotOutcome.FAILED | ApplicationShotOutcome.REFUSED:
                self.exit_code = ExitCode.FAILURE
        return self._result(shot, outcome, cause)

    def _failure(self, shot: ApplicationShot, staging: Path, error: SECaptureError) -> ApplicationShotResult:
        """Discard the staging file of a capture that failed and give the result of its shot.

        Args:
            shot (ApplicationShot): The shot.
            staging (Path): The staging file.
            error (SECaptureError): What the capture raised.

        Returns:
            ApplicationShotResult: The result, its outcome following the type of the error.
        """
        self.logger.debug("Discarding the staging file of a shot that was not captured.")
        ScreenshotFile().discard(staging)
        cause = error.cause
        match error:
            case SECaptureRefusedError():
                outcome = ApplicationShotOutcome.REFUSED
                cause = f"{error.cause} Account: {shot.account or 'none'}."
            case SECaptureStateNotReachedError() | SECaptureTargetUnreachableError():
                outcome = ApplicationShotOutcome.NOT_REACHED
            case SECaptureUnsupportedInterfaceError():
                outcome = ApplicationShotOutcome.NOT_CAPTURED
            case _:
                outcome = ApplicationShotOutcome.FAILED
        return self._missed(shot, outcome, cause, type(error).__name__)

    def _publish(
        self, shot: ApplicationShot, staging: Path, captured: CaptureResult, kept: List[ScreenshotEntry]
    ) -> ApplicationShotResult:
        """Publish the staging file of a capture and keep its manifest row.

        Args:
            shot (ApplicationShot): The shot.
            staging (Path): The staging file.
            captured (CaptureResult): What the capture reported.
            kept (List[ScreenshotEntry]): The manifest rows, to which a published one is added.

        Returns:
            ApplicationShotResult: ``TAKEN``, ``UNCHANGED``, or ``FAILED`` when the PNG cannot be written.
        """
        try:
            written = ScreenshotFile().publish(staging, self.root / shot.path)
        except SESpecScreenshotUnwritable as error:
            return self._missed(shot, ApplicationShotOutcome.FAILED, error.cause, type(error).__name__)
        kept.append(
            ScreenshotEntry(
                path=shot.path,
                screen=shot.screen,
                state=shot.state,
                persona=None,
                device=shot.device,
                theme=shot.theme,
                sources=shot.sources,
                width_px=captured.width_px,
                height_px=captured.height_px,
                digest=captured.digest,
                browser=captured.browser,
                system=captured.system,
                origin=CaptureOrigin.APPLICATION,
                account=shot.account,
                route=shot.route,
            )
        )
        self.logger.debug("Kept a manifest row.")
        return self._result(shot, ApplicationShotOutcome.TAKEN if written else ApplicationShotOutcome.UNCHANGED)

    def _record(self, kept: Sequence[ScreenshotEntry]) -> None:
        """Write the rows of the published shots into the manifest.

        Args:
            kept (Sequence[ScreenshotEntry]): The rows of the published shots.

        Raises:
            SESpecScreenshotManifestUnreadable: When the manifest cannot be read.
            SESpecScreenshotUnwritable: When the manifest cannot be written.
        """
        if not kept:
            self.logger.debug("No shot was published, so the manifest is left as it is.")
            return
        files = ScreenshotManifestFile()
        path = files.path(self.root / self.folder)
        files.write(path, files.read(path).with_entries(kept))
        self.logger.debug("Recorded %d manifest rows.", len(kept))

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Build the capture and initialise it.

        Raises:
            SECaptureUnavailableError: When no capture tool can be started.
        """
        self.capture = self._build_capture()
        try:
            await self.capture.initialize()
        except SECaptureError as error:
            self.logger.error("The capture cannot be initialised: %s.", type(error).__name__)
            raise
        self.logger.debug("Initialised the capture.")

    async def run(self) -> None:
        """Capture the shots in order, publish them and update the manifest.

        Raises:
            SECaptureUnavailableError: When the capture is not initialised or is no longer available.
            SESpecScreenshotManifestUnreadable: When the manifest cannot be read.
            SESpecScreenshotUnwritable: When the manifest cannot be written.
        """
        if self.capture is None:
            self.logger.error("The capture run is not initialised.")
            raise SECaptureUnavailableError("The capture is not initialised.", "Initialise the run before running it.")
        kept: List[ScreenshotEntry] = []
        stopped = False
        for shot, request in zip(self.shots, self.requests, strict=True):
            if stopped:
                self.results.append(
                    self._missed(
                        shot,
                        ApplicationShotOutcome.NOT_CAPTURED,
                        self.STOPPED_CAUSE,
                        SECaptureRefusedError.__name__,
                    )
                )
                continue
            staging = Path(request.output)
            try:
                captured = await self.capture.capture(request)
            except SECaptureUnavailableError as error:
                self.logger.error("The capture is unavailable: %s.", type(error).__name__)
                raise
            except SECaptureError as error:
                result = self._failure(shot, staging, error)
            else:
                result = self._publish(shot, staging, captured, kept)
            self.results.append(result)
            stopped = result.outcome == ApplicationShotOutcome.REFUSED
        self._record(kept)
        counts = Counter(result.outcome.value for result in self.results)
        self.logger.info("Handled %d shots: %s.", len(self.results), dict(sorted(counts.items())))

    async def close(self) -> None:
        """Close the capture and remove the staging files, never raising."""
        if self.capture is not None:
            try:
                await self.capture.close()
            except Exception as error:
                self.logger.warning("The capture cannot be closed: %s.", type(error).__name__)
        for request in self.requests:
            try:
                ScreenshotFile().discard(Path(request.output))
            except OSError as error:
                self.logger.warning("A staging file cannot be removed: %s.", type(error).__name__)
        self.logger.debug("Closed the capture run.")

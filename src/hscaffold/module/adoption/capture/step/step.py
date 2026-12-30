from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple, Type

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.adapter.capture.exception import (
    SECaptureDriverUnknownError,
    SECaptureDriverUnloadableError,
    SECaptureUnavailableError,
)
from hscaffold.model.module.adoption.capture.result.result import ApplicationShotResult
from hscaffold.model.module.adoption.capture.shot.shot import ApplicationShot
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.module.adoption.capture.account.account import CaptureAccountGuard
from hscaffold.module.adoption.capture.exception import (
    SEAdoptionCaptureRealAccountError,
    SEAdoptionCaptureSourceError,
)
from hscaffold.module.adoption.capture.plan.plan import ApplicationShotPlan
from hscaffold.module.adoption.capture.report.report import ApplicationCaptureReport
from hscaffold.module.adoption.capture.request.request import ApplicationRequestBuilder
from hscaffold.module.adoption.capture.run.factory.factory import ApplicationCaptureRunFactory
from hscaffold.module.adoption.capture.source.source import CaptureSource
from hscaffold.module.adoption.screen.application.application import RunningApplication
from hscaffold.module.adoption.screen.application.factory.factory import RunningApplicationFactory
from hscaffold.module.adoption.screen.exception import SEScreenConfigMissingError, SEScreenError
from hscaffold.module.adoption.step.step import AdoptStep
from hscaffold.module.spec.capture.driver.driver import CaptureDriver


class AdoptCaptureStep(AdoptStep):
    """Step of ``adopt`` that takes the screenshots of the running application (UC-F10-07, FL-F10-02).

    Attributes:
        STAGE (ClassVar[AdoptStage]): The stage the step performs, ``AdoptStage.CAPTURE``.
        KILLED (ClassVar[str]): The text printed when the application had to be killed.
        results (List[ApplicationShotResult]): One result per shot, empty until ``perform`` ends.
        logger (Logger): Logger instance.

    Notes:
        - The order is: the source, where a project without a graphical interface or an inventory is left alone
          (BR-F10-01), the account guard (BR-F10-06), the shots and requests, the application, the capture run, then
          the report and the exit code.
        - **The application is always closed, with its child processes, even on cancellation.**
        - **No credential, token or text of a page is logged** (REQ-T08-03).
        - The images go to the screenshots folder, and nothing is written in the application's folder.
    """

    STAGE: ClassVar[AdoptStage] = AdoptStage.CAPTURE
    KILLED: ClassVar[str] = "The application did not stop in time and was killed."

    def __init__(
        self,
        state: AdoptState,
        console: TerminalConsole,
        registry: Registry,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the step.

        Args:
            state (AdoptState): The state the steps of the flow share.
            console (TerminalConsole): The console the step talks to the person through.
            registry (Registry): The registry of packs and adapters.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__(state, console, registry)
        self.results: List[ApplicationShotResult] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _fail(self, cause: str, action: str, exit_code: ExitCode) -> None:
        """Print why no screenshot can be taken and what to do, and set the exit code.

        Args:
            cause (str): What is wrong.
            action (str): What the person can do.
            exit_code (ExitCode): The exit code of the step.
        """
        self.console.line(LineKind.FAILED, cause)
        self.console.line(LineKind.NEXT_STEP, action)
        self.exit_code = exit_code
        self.logger.info("Showed a capture failure with the exit code %d.", exit_code)

    def _application(self, base_url: str) -> RunningApplication:
        """Build the application of the project, as the screen step does.

        Args:
            base_url (str): The address the application answers at.

        Returns:
            RunningApplication: The application, not started.

        Raises:
            SEScreenConfigMissingError: When ``gui.adopt`` or its start command is not given.
        """
        config = HarnessConfigFile().load(self.state.root / CaptureSource.CONFIG_NAME)
        adopt = config.gui.adopt if config.gui is not None else None
        if adopt is None or not adopt.start_command:
            self.logger.error("The command that starts the application is not given.")
            raise SEScreenConfigMissingError(
                f"gui.adopt.start-command is not given in {CaptureSource.CONFIG_NAME}.",
                "Give the command that starts the application, then run the command again.",
            )
        self.logger.debug("Read the command that starts the application.")
        return RunningApplicationFactory(adopt.start_command, base_url, self.state.root, adopt.start_timeout_s).create()

    def _driver(self) -> Type[Capture]:
        """Load the capture driver that ``gui.capture.driver`` names.

        Returns:
            Type[Capture]: The class of the driver.

        Raises:
            SECaptureDriverUnknownError: When no installed package registers the name.
            SECaptureDriverUnloadableError: When the driver cannot be loaded.
        """
        config = HarnessConfigFile().load(self.state.root / CaptureSource.CONFIG_NAME)
        lookup = CaptureDriver()
        driver = lookup.resolve(lookup.chosen(config.gui))
        self.logger.debug("Loaded the capture driver %s.", driver.__name__)
        return driver

    def _plan(self, source: CaptureSource) -> Tuple[List[ApplicationShot], List[CaptureRequest], str]:
        """Plan the shots and their capture requests.

        Args:
            source (CaptureSource): The source of the capture.

        Returns:
            Tuple[List[ApplicationShot], List[CaptureRequest], str]: The shots, one request per shot, and the address
                of the application.

        Raises:
            SEAdoptionCaptureSourceError: When the configuration or the inventory cannot be used.
        """
        interfaces = source.interfaces()
        settings = source.settings()
        shots = ApplicationShotPlan().shots(source.targets(), interfaces, source.folder(), settings)
        base_url = source.base_url()
        builder = ApplicationRequestBuilder(self.state.root, base_url)
        declared = {interface.name: interface for interface in interfaces}
        requests = [builder.request(shot, declared[shot.interface], settings) for shot in shots]
        self.logger.debug("Planned %d shots.", len(shots))
        return shots, requests, base_url

    async def _capture(
        self,
        folder: str,
        shots: Sequence[ApplicationShot],
        requests: Sequence[CaptureRequest],
        base_url: str,
    ) -> None:
        """Start the application, capture the shots and report them, then close the application.

        Args:
            folder (str): The screenshots folder, relative to the project folder.
            shots (Sequence[ApplicationShot]): The shots to take.
            requests (Sequence[CaptureRequest]): One capture request per shot.
            base_url (str): The address of the application.

        Raises:
            SEScreenConfigMissingError: When the command that starts the application is not given.
            SECaptureDriverUnknownError: When no installed package registers ``gui.capture.driver``.
            SECaptureDriverUnloadableError: When the capture driver cannot be loaded.
        """
        application = self._application(base_url)
        driver = self._driver()
        try:
            try:
                await application.initialize()
            except SEScreenError as error:
                self.logger.error("The application did not start: %s.", type(error).__name__)
                self._fail(error.cause, error.action, error.EXIT_CODE)
                return
            run = ApplicationCaptureRunFactory(
                self.state.root, folder, shots, requests, base_url, driver=driver
            ).create()
            try:
                await run.execute()
            except SECaptureUnavailableError as error:
                self.logger.error("The screens cannot be captured: %s.", type(error).__name__)
                self._fail(error.cause, error.action, ExitCode.USAGE)
                return
        finally:
            await application.close()
            if application.killed:
                self.logger.warning("The application had to be killed.")
                self.console.line(LineKind.WARNING, self.KILLED)
        self.results = run.results
        ApplicationCaptureReport(self.console).write_results(run.results)
        self.exit_code = run.exit_code
        self.logger.info("Reported %d screenshots of the application.", len(run.results))

    ############################
    # Publicly Exposed Methods #
    ############################

    async def perform(self) -> None:
        """Take the screenshots of the application, or report why they cannot be taken."""
        source = CaptureSource(self.state.root)
        try:
            if not source.interfaces() or not source.targets():
                self.logger.info("There is no graphical interface or no screen, so no screenshot is taken.")
                return
            CaptureAccountGuard().refuse_real(source.accounts())
            shots, requests, base_url = self._plan(source)
            await self._capture(source.folder(), shots, requests, base_url)
        except SEAdoptionCaptureRealAccountError as error:
            self.logger.error("The capture is refused: %s.", type(error).__name__)
            self._fail(error.cause, error.action, ExitCode.USAGE)
        except SEAdoptionCaptureSourceError as error:
            self.logger.error("The capture source cannot be used: %s.", type(error).__name__)
            self._fail(error.cause, error.action, ExitCode.FAILURE)
        except (SECaptureDriverUnknownError, SECaptureDriverUnloadableError) as error:
            self.logger.error("The capture driver cannot be used: %s.", type(error).__name__)
            self._fail(error.cause, error.action, error.EXIT_CODE)
        except SEScreenConfigMissingError as error:
            self.logger.error("The application cannot be started: %s.", type(error).__name__)
            self._fail(error.cause, error.action, error.EXIT_CODE)

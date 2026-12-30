from __future__ import annotations

# Standard library imports
import asyncio
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple, Type, Union

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.interface.capture.config import CaptureConfig
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.core.config.interface.device.config import DeviceConfig
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.extension.adapter.capture.exception import SECaptureError
from hscaffold.model.extension.adapter.capture.settings.settings import CaptureSettings
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.model.module.spec.capture.result.result import CaptureResult
from hscaffold.model.module.spec.mockup.state.state import ScreenState
from hscaffold.model.module.spec.screenshot.enums import ScreenshotOutcome, ScreenshotReportFormat
from hscaffold.model.module.spec.screenshot.manifest.entry.entry import ScreenshotEntry
from hscaffold.model.module.spec.screenshot.manifest.manifest import ScreenshotManifest
from hscaffold.model.module.spec.screenshot.result.result import ScreenshotResult
from hscaffold.model.module.spec.screenshot.screenshot import Screenshot
from hscaffold.module.spec.capture.driver.driver import CaptureDriver
from hscaffold.module.spec.capture.factory.factory import CaptureFactory
from hscaffold.module.spec.flow import SpecFlow
from hscaffold.module.spec.mockup.mockup import SpecMockups
from hscaffold.module.spec.mockup.state.state import ScreenStateReader
from hscaffold.module.spec.screenshot.exception import SESpecScreenshotMockupMissing, SESpecScreenshotUnwritable
from hscaffold.module.spec.screenshot.file.file import ScreenshotFile
from hscaffold.module.spec.screenshot.manifest.manifest import ScreenshotManifestFile
from hscaffold.module.spec.screenshot.report.report import ScreenshotReport
from hscaffold.module.spec.screenshot.source.source import ScreenshotSources


class SpecScreenshots(SpecFlow):
    """Take the screenshot of every mock-up, on every device and in every theme.

    Attributes:
        COMMAND (ClassVar[str]): The command the flow runs for.
        DEFAULT_SCREENSHOTS (ClassVar[str]): The screenshots folder below the specifications folder.
        OFF_MESSAGE (ClassVar[str]): What is printed when the project declares no graphical interface.
        NATIVE_MESSAGE (ClassVar[str]): The message of a screenshot no tool can take.
        MISSING_SUFFIX (ClassVar[str]): The end of the problem of a missing mock-up.
        engine_version (str): The version of the engine.
        screen (Optional[str]): Take only this screen.
        device (Optional[str]): Take only on this device.
        theme (Optional[str]): Take only in this theme.
        force (bool): Take every screenshot again, even a fresh one.
        report_format (ScreenshotReportFormat): The format of the report.
        browser_path (Optional[str]): The browser executable, the driver's own when ``None``.
        registry (Registry): The registry that finds the capture driver ``gui.capture.driver`` names.
        logger (Logger): Logger instance.

    Notes:
        - Every rule lives in the classes this flow calls, it only orchestrates them.
        - **A page is never logged.**
        - A screenshot that no tool can take is reported as not captured, and is no failure.
    """

    COMMAND: ClassVar[str] = "hscaffold spec gui screenshots"
    DEFAULT_SCREENSHOTS: ClassVar[str] = "04-ux/screenshots"
    OFF_MESSAGE: ClassVar[str] = "Screenshots: off, no graphical interface is declared in harness.yaml."
    NATIVE_MESSAGE: ClassVar[str] = "not captured: native toolkit, see Q13"
    MISSING_SUFFIX: ClassVar[str] = "is missing."

    def __init__(
        self,
        roots: ScopeRoots,
        engine_version: str,
        folder: Optional[str] = None,
        screen: Optional[str] = None,
        device: Optional[str] = None,
        theme: Optional[str] = None,
        force: bool = False,
        report_format: ScreenshotReportFormat = ScreenshotReportFormat.TEXT,
        browser_path: Optional[str] = None,
        console: Optional[TerminalConsole] = None,
        registry: Optional[Registry] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The root folder of each scope, the project one is used.
            engine_version (str): The version of the engine.
            folder (Optional[str]): The specifications folder, the default one when ``None``.
            screen (Optional[str]): Take only this screen.
            device (Optional[str]): Take only on this device.
            theme (Optional[str]): Take only in this theme.
            force (bool): Take every screenshot again.
            report_format (ScreenshotReportFormat): The format of the report.
            browser_path (Optional[str]): The browser executable, the driver's own when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            registry (Optional[Registry]): The registry of the capture drivers, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, folder, console)
        self.logger = logger if logger else getLogger(__name__)
        self.engine_version = engine_version
        self.screen = screen
        self.device = device
        self.theme = theme
        self.force = force
        self.report_format = report_format
        self.browser_path = browser_path
        self.registry = registry if registry else Registry()

    ############################
    # Internal Helpers Methods #
    ############################

    def _wants(self, wanted: Optional[str], name: str) -> bool:
        """Tell whether a filter keeps a name.

        Args:
            wanted (Optional[str]): The filter, ``None`` for none.
            name (str): The device or theme name.

        Returns:
            bool: True when there is no filter or it names this one, whatever the case.
        """
        keep = wanted is None or wanted.lower() == name.lower()
        self.logger.debug("The filter %s the name %s.", "keeps" if keep else "drops", name)
        return keep

    def _engine(self, interface: InterfaceConfig) -> Optional[InterfaceEngine]:
        """Give the engine that shows an interface, as far as the capture is concerned.

        Args:
            interface (InterfaceConfig): The interface.

        Returns:
            Optional[InterfaceEngine]: The engine written, ``browser`` for a web or mobile one with none, else ``None``.
        """
        if interface.engine is not None:
            return interface.engine
        if interface.kind == InterfaceKind.DESKTOP:
            self.logger.debug("The desktop interface %s has no engine.", interface.name)
            return None
        return InterfaceEngine.BROWSER

    def _capture(self, driver: Type[Capture], requests: Sequence[CaptureRequest]) -> Capture:
        """Build a capture of the driver.

        Args:
            driver (Type[Capture]): The class of the driver.
            requests (Sequence[CaptureRequest]): The screenshots it takes.

        Returns:
            Capture: A new capture, not yet initialised.
        """
        settings = CaptureSettings(executable=self.browser_path, limit=os.cpu_count() or 1)
        self.logger.debug("Building a capture for %d requests.", len(requests))
        return CaptureFactory(driver, requests, settings).create()

    def _is_native(self, driver: Type[Capture], interface: InterfaceConfig) -> bool:
        """Tell whether no tool can photograph an interface.

        Args:
            driver (Type[Capture]): The class of the capture driver.
            interface (InterfaceConfig): The interface.

        Returns:
            bool: True for a desktop interface with no engine or a native one, or one the tool does not fit.
        """
        engine = self._engine(interface)
        native = engine is None or engine == InterfaceEngine.NATIVE or not self._fits(driver, interface)
        self.logger.debug("The interface %s is %s.", interface.name, "native" if native else "capturable")
        return native

    def _fits(self, driver: Type[Capture], interface: InterfaceConfig) -> bool:
        """Tell whether the capture driver can photograph an interface.

        Args:
            driver (Type[Capture]): The class of the capture driver.
            interface (InterfaceConfig): The interface.

        Returns:
            bool: True when its kind, engine and the mock-up origin are all listed.
        """
        engine = self._engine(interface)
        if engine is None:
            self.logger.debug("The interface %s has no engine to fit.", interface.name)
            return False
        capabilities = self._capture(driver, []).capabilities()
        return capabilities.fits(interface.kind, engine, CaptureOrigin.MOCK_UP)

    def _result(self, shot: Screenshot, outcome: ScreenshotOutcome, message: Optional[str] = None) -> ScreenshotResult:
        """Build the result of one screenshot and log it.

        Args:
            shot (Screenshot): The screenshot.
            outcome (ScreenshotOutcome): What the run did.
            message (Optional[str]): A message about the outcome.

        Returns:
            ScreenshotResult: The result.
        """
        result = ScreenshotResult(
            path=shot.path,
            screen=shot.screen,
            state=shot.state,
            persona=shot.persona,
            device=shot.device,
            theme=shot.theme,
            outcome=outcome,
            message=message,
        )
        match outcome:
            case ScreenshotOutcome.FAILED:
                self.logger.warning("The screenshot %s of %s failed.", shot.state, shot.screen)
            case ScreenshotOutcome.KEPT:
                self.logger.info("Kept the screenshot %s.", shot.path)
            case ScreenshotOutcome.NOT_CAPTURED:
                self.logger.info("The screenshot %s is not captured.", shot.path)
            case ScreenshotOutcome.WRITTEN:
                self.logger.info("The screenshot %s is written.", shot.path)
        return result

    def _is_fresh(self, shot: Screenshot, manifest: ScreenshotManifest) -> bool:
        """Tell whether the PNG of a screenshot is up to date.

        Args:
            shot (Screenshot): The screenshot.
            manifest (ScreenshotManifest): The manifest read.

        Returns:
            bool: True when no force is asked, the PNG exists and the manifest holds the same sources.
        """
        if self.force or not (self.root / shot.path).is_file():
            self.logger.debug("The screenshot %s is not fresh.", shot.path)
            return False
        entry = manifest.entry(shot.path)
        return entry is not None and entry.sources == shot.sources

    def _request(
        self,
        shot: Screenshot,
        interface: InterfaceConfig,
        device: DeviceConfig,
        capture: CaptureConfig,
    ) -> CaptureRequest:
        """Build the capture request of one screenshot.

        Args:
            shot (Screenshot): The screenshot.
            interface (InterfaceConfig): Its interface.
            device (DeviceConfig): Its device.
            capture (CaptureConfig): The capture settings.

        Returns:
            CaptureRequest: The request, writing to the staging file beside the PNG.
        """
        engine = self._engine(interface) or InterfaceEngine.BROWSER
        output = ScreenshotFile().staging(self.root / shot.path)
        self.logger.debug("Built the capture request of %s.", shot.path)
        return CaptureRequest(
            interface=interface.name,
            kind=interface.kind,
            engine=engine,
            origin=CaptureOrigin.MOCK_UP,
            target=str(self.root / shot.mockup),
            screen=shot.screen,
            state=shot.state,
            device=device,
            theme=shot.theme,
            locale=capture.locale,
            timezone=capture.timezone,
            clock=capture.clock,
            output=str(output),
            timeout_s=capture.timeout_s,
        )

    def _entry(self, shot: Screenshot, result: CaptureResult) -> ScreenshotEntry:
        """Build the manifest row of a captured screenshot.

        Args:
            shot (Screenshot): The screenshot.
            result (CaptureResult): What the capture reported.

        Returns:
            ScreenshotEntry: The row.
        """
        self.logger.debug("Built the manifest row of %s.", shot.path)
        return ScreenshotEntry(
            path=shot.path,
            screen=shot.screen,
            state=shot.state,
            persona=shot.persona,
            device=shot.device,
            theme=shot.theme,
            sources=shot.sources,
            width_px=result.width_px,
            height_px=result.height_px,
            digest=result.digest,
            browser=result.browser,
            system=result.system,
        )

    def _settle(
        self,
        shot: Screenshot,
        outcome: Union[CaptureResult, SECaptureError],
        entries: List[ScreenshotEntry],
    ) -> ScreenshotResult:
        """Publish or discard the staging file of one capture.

        Args:
            shot (Screenshot): The screenshot.
            outcome (Union[CaptureResult, SECaptureError]): What the capture gave.
            entries (List[ScreenshotEntry]): The manifest rows, to which a published one is added.

        Returns:
            ScreenshotResult: The result of the screenshot.
        """
        files = ScreenshotFile()
        final = self.root / shot.path
        staging = files.staging(final)
        match outcome:
            case SECaptureError():
                files.discard(staging)
                return self._result(shot, ScreenshotOutcome.FAILED, outcome.cause)
            case CaptureResult():
                try:
                    written = files.publish(staging, final)
                except SESpecScreenshotUnwritable as error:
                    self.logger.warning("The screenshot %s cannot be written.", shot.path)
                    return self._result(shot, ScreenshotOutcome.FAILED, error.cause)
                entries.append(self._entry(shot, outcome))
                return self._result(shot, ScreenshotOutcome.WRITTEN if written else ScreenshotOutcome.KEPT)

    def _capture_all(self, driver: Type[Capture], requests: Sequence[CaptureRequest]) -> Capture:
        """Capture the requests with one capture.

        Args:
            driver (Type[Capture]): The class of the capture driver.
            requests (Sequence[CaptureRequest]): The requests.

        Returns:
            Capture: The capture that ran, which holds the outcomes.

        Notes:
            - The folder of each output is created first, so that a driver only writes its file.
        """
        for request in requests:
            Path(request.output).parent.mkdir(parents=True, exist_ok=True)
        capture = self._capture(driver, requests)
        asyncio.run(capture.execute())
        self.logger.debug("Captured %d requests.", len(requests))
        return capture

    ############################
    # Publicly Exposed Methods #
    ############################

    def screenshots_folder(self, config: HarnessConfig) -> str:
        """Give the screenshots folder.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            str: ``gui.screenshots.folder`` when set, else the default below the specifications folder.
        """
        if config.gui is not None and config.gui.screenshots is not None and config.gui.screenshots.folder:
            self.logger.debug("The screenshots folder is set in harness.yaml.")
            return config.gui.screenshots.folder
        return f"{self.folder}/{self.DEFAULT_SCREENSHOTS}"

    def capture_config(self, config: HarnessConfig) -> CaptureConfig:
        """Give the capture settings.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            CaptureConfig: ``gui.capture`` when set, else the defaults of its section.
        """
        if config.gui is not None and config.gui.capture is not None:
            return config.gui.capture
        self.logger.debug("The capture settings are the defaults.")
        return CaptureConfig.model_validate({})

    def screenshot_targets(
        self, config: HarnessConfig, states: Sequence[ScreenState]
    ) -> Tuple[List[Tuple[Screenshot, InterfaceConfig, DeviceConfig]], List[str]]:
        """List the screenshots to consider and the problems.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            states (Sequence[ScreenState]): The states of every screen.

        Returns:
            Tuple[List[Tuple[Screenshot, InterfaceConfig, DeviceConfig]], List[str]]: Each screenshot with its
                interface and device, and the problems as ``<page>:<line>: <reason>``.
        """
        items, problems = SpecMockups(self.roots, self.engine_version, self.folder, screen=self.screen).targets(
            config, states
        )
        folder = self.screenshots_folder(config)
        capture = self.capture_config(config)
        interfaces = {item.name: item for item in (config.gui.interfaces if config.gui else [])}
        targets: List[Tuple[Screenshot, InterfaceConfig, DeviceConfig]] = []
        for mockup, state in items:
            interface = interfaces[mockup.interface]
            device = next(item for item in interface.devices if item.name == mockup.device)
            if not self._wants(self.device, device.name):
                continue
            try:
                for theme in [item for item in interface.themes if self._wants(self.theme, item)]:
                    where = f"{mockup.persona.lower()}/" if mockup.persona else ""
                    stem = Path(state.page).stem
                    shot = Screenshot(
                        path=f"{folder}/{state.owner}/{where}{stem}-{state.state}-{device.name}-{theme}.png",
                        origin=CaptureOrigin.MOCK_UP,
                        screen=mockup.screen,
                        state=mockup.state,
                        persona=mockup.persona,
                        interface=interface.name,
                        device=device.name,
                        theme=theme,
                        mockup=mockup.path,
                        sources=ScreenshotSources().digest(self.root / mockup.path, device, theme, capture),
                    )
                    targets.append((shot, interface, device))
            except SESpecScreenshotMockupMissing:
                problems.append(
                    f"{state.page}:{state.line}: The mock-up {mockup.path} of {mockup.screen} {mockup.state} "
                    + self.MISSING_SUFFIX
                )
        self.logger.debug("Found %d screenshots to consider and %d problems.", len(targets), len(problems))
        return targets, problems

    def screenshots(self) -> ExitCode:
        """Take the screenshot of every mock-up, publish them whole and update the manifest.

        Returns:
            ExitCode: ``FAILURE`` when a screenshot failed or a mock-up is missing, else ``SUCCESS``.

        Raises:
            SELifecycleConfigRefused: When ``harness.yaml`` cannot be used.
            SESpecModuleOff: When ``modules.specs`` is false.
            SESpecFolderInvalid: When the folder is not a folder below the project root.
            SECaptureDriverUnknownError: When no installed package registers ``gui.capture.driver``.
            SECaptureDriverUnloadableError: When the capture driver cannot be loaded.
            SECaptureUnavailableError: When no browser can be launched.
            SESpecScreenshotManifestUnreadable: When the manifest cannot be read.
            SESpecScreenshotUnwritable: When the manifest cannot be written.
        """
        config = self._spec_config()
        gui = config.gui
        if gui is None or not gui.is_declared:
            self.logger.info("No graphical interface is declared, so there are no screenshots.")
            self.console.write(self.OFF_MESSAGE)
            return ExitCode.SUCCESS
        self.folder = self._normalised_folder(self.folder)
        lookup = CaptureDriver(self.registry)
        driver = lookup.resolve(lookup.chosen(config.gui))
        asyncio.run(self._capture(driver, []).execute())
        states, problems = ScreenStateReader(self.root, self.folder).states(gui.states)
        targets, found = self.screenshot_targets(config, states)
        problems.extend(found)
        capture = self.capture_config(config)
        manifest_path = ScreenshotManifestFile().path(self.root / self.screenshots_folder(config))
        manifest = ScreenshotManifestFile().read(manifest_path)
        results: Dict[int, ScreenshotResult] = {}
        pending: Dict[int, CaptureRequest] = {}
        for index, (shot, interface, device) in enumerate(targets):
            if self._is_fresh(shot, manifest):
                results[index] = self._result(shot, ScreenshotOutcome.KEPT)
            elif self._is_native(driver, interface):
                results[index] = self._result(shot, ScreenshotOutcome.NOT_CAPTURED, self.NATIVE_MESSAGE)
            else:
                pending[index] = self._request(shot, interface, device, capture)
        entries: List[ScreenshotEntry] = []
        if pending:
            outcomes = self._capture_all(driver, list(pending.values())).outcomes
            for index, outcome in zip(pending, outcomes, strict=True):
                results[index] = self._settle(targets[index][0], outcome, entries)
        if entries:
            ScreenshotManifestFile().write(manifest_path, manifest.with_entries(entries))
        ordered = [results[index] for index in sorted(results)]
        ScreenshotReport(self.console).write_screenshots(ordered, problems, self.report_format)
        failed = any(item.outcome == ScreenshotOutcome.FAILED for item in ordered)
        failed = failed or any(problem.endswith(self.MISSING_SUFFIX) for problem in problems)
        self.logger.info("Handled %d screenshots, %d problems.", len(ordered), len(problems))
        return ExitCode.FAILURE if failed else ExitCode.SUCCESS

from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.git.process.process import GitProcess
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.core.config.interface.device.config import DeviceConfig
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.freshness.enums import (
    FreshnessCheck,
    FreshnessProblem,
    FreshnessReportFormat,
    FreshnessStatus,
)
from hscaffold.model.module.spec.freshness.finding.finding import FreshnessFinding
from hscaffold.model.module.spec.mockup.mockup import Mockup
from hscaffold.model.module.spec.mockup.state.state import ScreenState
from hscaffold.model.module.spec.screenshot.screenshot import Screenshot
from hscaffold.module.spec.exception import SESpecFolderMissing
from hscaffold.module.spec.flow import SpecFlow
from hscaffold.module.spec.freshness.mockup.mockup import MockupFreshness
from hscaffold.module.spec.freshness.orphan.orphan import OrphanFinder
from hscaffold.module.spec.freshness.report.report import FreshnessReport
from hscaffold.module.spec.freshness.scope.scope import FreshnessScope
from hscaffold.module.spec.freshness.screenshot.screenshot import ScreenshotFreshness
from hscaffold.module.spec.mockup.mockup import SpecMockups
from hscaffold.module.spec.mockup.state.state import ScreenStateReader
from hscaffold.module.spec.screenshot.manifest.manifest import ScreenshotManifestFile
from hscaffold.module.spec.screenshot.screenshot import SpecScreenshots


class SpecFreshness(SpecFlow):
    """Check that every screen state has a fresh mock-up and screenshot (UC-F10-05).

    Attributes:
        COMMAND (ClassVar[str]): The command the flow runs for.
        engine_version (str): The version of the engine.
        screen (Optional[str]): Check only this screen.
        changed (bool): Check only what changed since the base.
        base (Optional[str]): The reference the changes are counted from.
        report_format (FreshnessReportFormat): The format of the report.
        git (Optional[GitProcess]): The Git process, a new one when ``None``.
        logger (Logger): Logger instance.

    Notes:
        - Every rule lives in the classes this flow calls, it only orchestrates them.
        - **It writes no file, starts no browser and makes no network call.** Git is used only for ``--changed``.
    """

    COMMAND: ClassVar[str] = "hscaffold spec gui check"

    def __init__(
        self,
        roots: ScopeRoots,
        engine_version: str,
        folder: Optional[str] = None,
        screen: Optional[str] = None,
        changed: bool = False,
        base: Optional[str] = None,
        report_format: FreshnessReportFormat = FreshnessReportFormat.TEXT,
        git: Optional[GitProcess] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The root folder of each scope, the project one is used.
            engine_version (str): The version of the engine.
            folder (Optional[str]): The specifications folder, the default one when ``None``.
            screen (Optional[str]): Check only this screen.
            changed (bool): Check only what changed since the base.
            base (Optional[str]): The reference the changes are counted from.
            report_format (FreshnessReportFormat): The format of the report.
            git (Optional[GitProcess]): The Git process, a new one when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, folder, console)
        self.logger = logger if logger else getLogger(__name__)
        self.engine_version = engine_version
        self.screen = screen
        self.changed = changed
        self.base = base
        self.report_format = report_format
        self.git = git

    ############################
    # Internal Helpers Methods #
    ############################

    def _page_finding(self, problem: str) -> FreshnessFinding:
        """Build the failure of one problem of a screen page.

        Args:
            problem (str): The problem, as ``<page>:<line>: <reason>``.

        Returns:
            FreshnessFinding: The finding about the page.
        """
        page = problem.split(":", 1)[0]
        self.logger.debug("The page %s is invalid.", page)
        return FreshnessFinding(
            status=FreshnessStatus.FAIL,
            check=FreshnessCheck.PAGE,
            problem=FreshnessProblem.INVALID,
            message=problem,
            path=page,
        )

    def _findings(
        self,
        config: HarnessConfig,
        interfaces: Sequence[InterfaceConfig],
        items: Sequence[Tuple[Mockup, ScreenState]],
        shots: Sequence[Tuple[Screenshot, InterfaceConfig, DeviceConfig]],
        problems: Sequence[str],
    ) -> List[FreshnessFinding]:
        """Gather the findings of the pages, the mock-ups and the screenshots kept.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            interfaces (Sequence[InterfaceConfig]): The declared interfaces.
            items (Sequence[Tuple[Mockup, ScreenState]]): The mock-ups, each with its state.
            shots (Sequence[Tuple[Screenshot, InterfaceConfig, DeviceConfig]]): Each screenshot with its interface
                and device.
            problems (Sequence[str]): The problems of the pages.

        Returns:
            List[FreshnessFinding]: The findings, in no particular order.
        """
        judge = ScreenshotFreshness(self.root)
        findings = [self._page_finding(problem) for problem in problems]
        drawn = MockupFreshness(self.root).judge(items, interfaces)
        findings += drawn
        mockups = {mockup.path: mockup for mockup, _ in items}
        named = {interface.name: interface for interface in interfaces}
        for finding in drawn:
            if finding.problem is FreshnessProblem.MISSING:
                mockup = mockups[str(finding.path)]
                findings += judge.missing(mockup, named[mockup.interface])
        stale = [str(finding.path) for finding in drawn if finding.problem is FreshnessProblem.STALE]
        folder = SpecScreenshots(self.roots, self.engine_version, self.folder).screenshots_folder(config)
        findings += judge.judge(shots, self.root / folder / ScreenshotManifestFile.NAME, stale)
        self.logger.debug("Gathered %d findings, %d mock-ups being stale.", len(findings), len(stale))
        return findings

    ############################
    # Publicly Exposed Methods #
    ############################

    def check(self) -> ExitCode:
        """Check the mock-ups and screenshots of every screen state and write the report.

        Returns:
            ExitCode: ``FAILURE`` when a finding fails, else ``SUCCESS``. Notes never change it.

        Raises:
            SELifecycleConfigRefused: When ``harness.yaml`` is missing, unreadable or invalid.
            SESpecModuleOff: When ``modules.specs`` is false.
            SESpecFolderInvalid: When the folder is not a folder below the project root.
            SESpecFolderMissing: When the folder does not exist.
            SESpecPageUnreadable: When a page cannot be read as UTF-8 text.
            SESpecBaseUnreadable: When the base cannot be read.
            SESpecFreshnessOptionsInvalid: When the options are wrong or the screen has no page.
        """
        scope = FreshnessScope(self.root, self.screen, self.changed, self.base, self.git)
        scope.validate()
        config = self._spec_config()
        gui = config.gui
        if gui is None or not gui.is_declared:
            self.logger.info("No graphical interface is declared, so there is nothing to check.")
            FreshnessReport(self.console).write_off(self.report_format)
            return ExitCode.SUCCESS
        self.folder = self._normalised_folder(self.folder)
        if not (self.root / self.folder).is_dir():
            self.logger.error("The specifications folder %s does not exist.", self.folder)
            raise SESpecFolderMissing(
                f"Cannot check: {self.folder} does not exist.",
                "Give the folder of the specifications, such as docs/specs.",
            )
        states, problems = ScreenStateReader(self.root, self.folder).states(gui.states)
        drawings = SpecMockups(self.roots, self.engine_version, self.folder)
        items, found = drawings.targets(config, states)
        problems += found
        captures = SpecScreenshots(self.roots, self.engine_version, self.folder)
        shots = captures.screenshot_targets(config, states)[0]
        changed_files = asyncio.run(scope.changed_files())
        pages = scope.pages(states, items, [shot for shot, _, _ in shots], gui.interfaces, problems, changed_files)
        if pages is not None:
            states = [state for state in states if state.page in pages]
            items = [(mockup, state) for mockup, state in items if state.page in pages]
            kept = {mockup.path for mockup, _ in items}
            shots = [target for target in shots if target[0].mockup in kept]
            problems = [problem for problem in problems if problem.split(":", 1)[0] in pages]
        findings = self._findings(config, gui.interfaces, items, shots, problems)
        if not scope.is_partial():
            expected = [mockup.path for mockup, _ in items] + [shot.path for shot, _, _ in shots]
            findings += OrphanFinder(self.root).find(
                drawings.mockups_folder(config), captures.screenshots_folder(config), expected
            )
        report = FreshnessReport(self.console)
        report.write_findings(
            report.ordered(findings),
            self.report_format,
            screens=len({state.page for state in states}),
            states=len(states),
        )
        failed = any(finding.status is FreshnessStatus.FAIL for finding in findings)
        self.logger.info("The freshness check found %d findings.", len(findings))
        return ExitCode.FAILURE if failed else ExitCode.SUCCESS

from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple, Type

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.orchestrator.routing.exception import SERoutingError
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.mockup.enums import MockupOutcome, MockupReportFormat
from hscaffold.model.module.spec.mockup.mockup import Mockup
from hscaffold.model.module.spec.mockup.result.result import MockupResult
from hscaffold.model.module.spec.mockup.state.state import ScreenState
from hscaffold.module.spec.capture.driver.driver import CaptureDriver
from hscaffold.module.spec.flow import SpecFlow
from hscaffold.module.spec.mockup.browser.factory.factory import MockupBrowserFactory
from hscaffold.module.spec.mockup.exception import SESpecMockupAgentFailed, SESpecMockupUnwritable
from hscaffold.module.spec.mockup.file.file import MockupFile
from hscaffold.module.spec.mockup.generation.generation import MockupGeneration
from hscaffold.module.spec.mockup.privacy.privacy import PrivacyScan
from hscaffold.module.spec.mockup.report.report import MockupReport
from hscaffold.module.spec.mockup.skeleton.skeleton import MockupSkeleton
from hscaffold.module.spec.mockup.source.source import MockupSources
from hscaffold.module.spec.mockup.state.state import ScreenStateReader


class SpecMockups(SpecFlow):
    """Generate, check and write the mock-up of every state of every screen.

    Attributes:
        COMMAND (ClassVar[str]): The command the flow runs for, written in the stamp of each file.
        DEFAULT_MOCKUPS (ClassVar[str]): The mock-ups folder below the specifications folder.
        OFF_MESSAGE (ClassVar[str]): What is printed when the project declares no graphical interface.
        ENTITY_FOLDER (ClassVar[str]): The folder of the entity pages, below the specifications folder.
        engine_version (str): The version of the engine, written in the stamp of each file.
        screen (Optional[str]): Draw only this screen, whatever the case.
        state (Optional[str]): Draw only this state.
        persona (Optional[str]): Draw only this persona.
        interface (Optional[str]): Draw only this interface.
        force (bool): Draw every mock-up again, even a fresh one.
        report_format (MockupReportFormat): The format of the report.
        adapter (Optional[AiToolAdapter]): The AI tool to use, the first configured one when ``None``.
        browser_path (Optional[str]): The Chromium executable, Playwright's own when ``None``.
        registry (Registry): The registry that finds the capture drivers.
        logger (Logger): Logger instance.

    Notes:
        - Every rule lives in the classes this flow calls, it only orchestrates them.
        - **Neither the HTML nor the text of a finding is ever logged.**
        - A mock-up is written whole or not at all, and only once a browser opened it with no error.
    """

    COMMAND: ClassVar[str] = "hscaffold spec gui mockups"
    DEFAULT_MOCKUPS: ClassVar[str] = "04-ux/mockups"
    OFF_MESSAGE: ClassVar[str] = "Mock-ups: off, no graphical interface is declared in harness.yaml."
    ENTITY_FOLDER: ClassVar[str] = "data"

    def __init__(
        self,
        roots: ScopeRoots,
        engine_version: str,
        folder: Optional[str] = None,
        screen: Optional[str] = None,
        state: Optional[str] = None,
        persona: Optional[str] = None,
        interface: Optional[str] = None,
        force: bool = False,
        report_format: MockupReportFormat = MockupReportFormat.TEXT,
        adapter: Optional[AiToolAdapter] = None,
        browser_path: Optional[str] = None,
        console: Optional[TerminalConsole] = None,
        registry: Optional[Registry] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The root folder of each scope, the project one is used.
            engine_version (str): The version of the engine, written in the stamp of each file.
            folder (Optional[str]): The specifications folder, the default one when ``None``.
            screen (Optional[str]): Draw only this screen.
            state (Optional[str]): Draw only this state.
            persona (Optional[str]): Draw only this persona.
            interface (Optional[str]): Draw only this interface.
            force (bool): Draw every mock-up again.
            report_format (MockupReportFormat): The format of the report.
            adapter (Optional[AiToolAdapter]): The AI tool to use, the first configured one when ``None``.
            browser_path (Optional[str]): The Chromium executable, Playwright's own when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            registry (Optional[Registry]): The registry of the capture drivers, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, folder, console)
        self.logger = logger if logger else getLogger(__name__)
        self.engine_version = engine_version
        self.screen = screen
        self.state = state
        self.persona = persona
        self.interface = interface
        self.force = force
        self.report_format = report_format
        self.adapter = adapter
        self.browser_path = browser_path
        self.registry = registry if registry else Registry()

    ############################
    # Internal Helpers Methods #
    ############################

    def _owner(self, state: ScreenState) -> str:
        """Turn the owner folder of a state into the capability code of an interface.

        Args:
            state (ScreenState): The screen state.

        Returns:
            str: The capability code, ``F6`` for ``f06``.
        """
        return "F" + str(int(state.owner[1:]))

    def _interface_of(self, config: HarnessConfig, state: ScreenState) -> Optional[InterfaceConfig]:
        """Pick the interface a state belongs to.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            state (ScreenState): The screen state.

        Returns:
            Optional[InterfaceConfig]: The interface that names the owner, else the first without an owner, else
                ``None``.
        """
        interfaces = config.gui.interfaces if config.gui else []
        owner = self._owner(state)
        for interface in interfaces:
            if interface.screens_owner == owner:
                self.logger.debug("The screen %s belongs to the interface of its owner.", state.screen)
                return interface
        for interface in interfaces:
            if interface.screens_owner is None:
                self.logger.debug("The screen %s belongs to the first shared interface.", state.screen)
                return interface
        self.logger.debug("The screen %s has no interface.", state.screen)
        return None

    def _is_wanted(self, state: ScreenState) -> bool:
        """Tell whether the filters keep a state.

        Args:
            state (ScreenState): The screen state.

        Returns:
            bool: True when the state has images and passes the screen and state filters.
        """
        if not state.has_images:
            self.logger.debug("The state %s of %s has no images.", state.state, state.screen)
            return False
        if self.screen is not None and state.screen.lower() != self.screen.lower():
            return False
        return self.state is None or state.state.lower() == self.state.lower()

    def _personas(self, state: ScreenState) -> List[Optional[str]]:
        """List the personas a state is drawn for, after the persona filter.

        Args:
            state (ScreenState): The screen state.

        Returns:
            List[Optional[str]]: One persona each when the row has several, else ``None``.
        """
        wanted = self.persona.lower() if self.persona is not None else None
        self.logger.debug("The state %s has %d personas.", state.state, len(state.personas))
        if len(state.personas) < 2:
            keep = wanted is None or any(persona.lower() == wanted for persona in state.personas)
            return [None] if keep else []
        return [persona for persona in state.personas if wanted is None or persona.lower() == wanted]

    def _entity_page(self, entity: str) -> Optional[Path]:
        """Find the page of an entity.

        Args:
            entity (str): The entity ID.

        Returns:
            Optional[Path]: The page, or ``None`` when there is none.
        """
        prefix = entity.lower() + "-"
        pages = sorted((self.root / self.folder).rglob("*.md"))
        for page in pages:
            if page.parent.name == self.ENTITY_FOLDER and page.name.lower().startswith(prefix):
                return page
        self.logger.debug("The entity %s has no page.", entity)
        return None

    def _fields(self, state: ScreenState) -> List[str]:
        """List the fields of the entities of a state.

        Args:
            state (ScreenState): The screen state.

        Returns:
            List[str]: The fields, each once, in order of appearance.
        """
        fields: List[str] = []
        for entity in state.entities:
            page = self._entity_page(entity)
            for name in MockupSkeleton().fields(page) if page is not None else []:
                if name not in fields:
                    fields.append(name)
        self.logger.debug("The state %s shows %d fields.", state.state, len(fields))
        return fields

    def _result(self, mockup: Mockup, outcome: MockupOutcome, message: Optional[str] = None) -> MockupResult:
        """Build the result of one mock-up and log it.

        Args:
            mockup (Mockup): The mock-up.
            outcome (MockupOutcome): What the run did.
            message (Optional[str]): A message about the outcome.

        Returns:
            MockupResult: The result.
        """
        result = MockupResult(
            path=mockup.path,
            screen=mockup.screen,
            state=mockup.state,
            device=mockup.device,
            persona=mockup.persona,
            outcome=outcome,
            message=message,
        )
        match outcome:
            case MockupOutcome.FAILED:
                self.logger.warning("The mock-up %s of %s failed.", mockup.state, mockup.screen)
            case MockupOutcome.KEPT:
                self.logger.info("Kept the mock-up %s.", mockup.path)
            case MockupOutcome.SKELETON | MockupOutcome.WRITTEN:
                self.logger.info("The mock-up %s is %s.", mockup.path, outcome.value)
        return result

    def _is_fresh(self, mockup: Mockup, has_tool: bool) -> bool:
        """Tell whether the file of a mock-up is up to date.

        Args:
            mockup (Mockup): The mock-up.
            has_tool (bool): Whether an AI tool can draw it.

        Returns:
            bool: True when no force is asked, the sources match, and it is no skeleton while a tool is available.
        """
        path = self.root / mockup.path
        file = MockupFile()
        if self.force or file.sources(path) != mockup.sources:
            self.logger.debug("The mock-up %s is not fresh.", mockup.path)
            return False
        return not (has_tool and file.is_skeleton(path))

    def _skeletons(
        self, config: HarnessConfig, items: Sequence[Tuple[Mockup, ScreenState]], indexes: Sequence[int]
    ) -> Dict[int, str]:
        """Render the skeleton of each mock-up.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            items (Sequence[Tuple[Mockup, ScreenState]]): Every mock-up with its state.
            indexes (Sequence[int]): The mock-ups to render.

        Returns:
            Dict[int, str]: The HTML of each, by index.
        """
        skeleton = MockupSkeleton()
        drawn: Dict[int, str] = {}
        for index in indexes:
            mockup, state = items[index]
            interface = self._interface_of(config, state)
            tokens = interface.design_tokens if interface is not None else None
            drawn[index] = skeleton.render(mockup, state, self._fields(state), tokens)
        self.logger.debug("Rendered %d skeletons.", len(drawn))
        return drawn

    def _stamped(
        self, drawn: Dict[int, str], items: Sequence[Tuple[Mockup, ScreenState]], skeleton: bool
    ) -> Dict[int, str]:
        """Stamp the meta tags on each page.

        Args:
            drawn (Dict[int, str]): The HTML of each mock-up, by index.
            items (Sequence[Tuple[Mockup, ScreenState]]): Every mock-up with its state.
            skeleton (bool): Whether the pages are skeletons.

        Returns:
            Dict[int, str]: The stamped pages, by index.
        """
        file = MockupFile()
        stamped = {
            index: file.stamp(html, items[index][0].sources, self.generated_by(), skeleton)
            for index, html in drawn.items()
        }
        self.logger.debug("Stamped %d pages.", len(stamped))
        return stamped

    def _briefs(
        self,
        config: HarnessConfig,
        generation: MockupGeneration,
        items: Sequence[Tuple[Mockup, ScreenState]],
        indexes: Sequence[int],
    ) -> Dict[int, str]:
        """Fill the brief of each mock-up.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            generation (MockupGeneration): The call of the agent.
            items (Sequence[Tuple[Mockup, ScreenState]]): Every mock-up with its state.
            indexes (Sequence[int]): The mock-ups to brief.

        Returns:
            Dict[int, str]: The brief of each, by index.
        """
        language = config.gui.default_language if config.gui else "en"
        sources = MockupSources(self.root)
        briefs: Dict[int, str] = {}
        for index in indexes:
            mockup, state = items[index]
            interface = self._interface_of(config, state)
            tokens = interface.design_tokens if interface is not None else None
            briefs[index] = generation.brief(mockup, state, sources.paths(state, mockup.persona, tokens), language)
        self.logger.debug("Filled %d briefs.", len(briefs))
        return briefs

    def _limit(self, config: HarnessConfig) -> int:
        """Give the number of agents that may run at once.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            int: ``orchestrator.max_agents``, the default of its section when unset.
        """
        section = config.orchestrator if config.orchestrator else OrchestratorConfig.model_validate({})
        self.logger.debug("At most %d agents run at once.", section.max_agents)
        return section.max_agents

    def _fail_all(
        self,
        results: Dict[int, MockupResult],
        items: Sequence[Tuple[Mockup, ScreenState]],
        messages: Dict[int, str],
    ) -> None:
        """Record a failure for each message.

        Args:
            results (Dict[int, MockupResult]): The results so far, by index.
            items (Sequence[Tuple[Mockup, ScreenState]]): Every mock-up with its state.
            messages (Dict[int, str]): The message of each failed mock-up, by index.
        """
        self.logger.debug("Recording %d failures.", len(messages))
        for index, message in messages.items():
            results[index] = self._result(items[index][0], MockupOutcome.FAILED, message)

    def _settle(
        self,
        stamped: Dict[int, str],
        items: Sequence[Tuple[Mockup, ScreenState]],
        results: Dict[int, MockupResult],
        skeleton: bool,
        driver: Type[Capture],
    ) -> Dict[int, str]:
        """Scan, open and write the pages, whole or not at all.

        Args:
            stamped (Dict[int, str]): The stamped page of each mock-up, by index.
            items (Sequence[Tuple[Mockup, ScreenState]]): Every mock-up with its state.
            results (Dict[int, MockupResult]): The results so far, by index, completed here.
            skeleton (bool): Whether the pages are skeletons.
            driver (Type[Capture]): The class of the capture driver that opens the pages.

        Returns:
            Dict[int, str]: The console messages of the pages the browser found unclean, by index.

        Notes:
            - A page with real-looking personal data fails at once, with no retry.
            - The staging files are always removed.
        """
        file = MockupFile()
        staged: Dict[int, Path] = {}
        unclean: Dict[int, str] = {}
        try:
            for index, html in stamped.items():
                mockup, _ = items[index]
                findings = PrivacyScan().scan(html)
                if findings:
                    found = ", ".join(finding.text for finding in findings)
                    self.logger.debug("The page of %s has %d findings.", mockup.screen, len(findings))
                    results[index] = self._result(
                        mockup,
                        MockupOutcome.FAILED,
                        f"{mockup.screen} {mockup.state}: real-looking personal data: {found}.",
                    )
                    continue
                staging = file.staging_path(self.root / mockup.path)
                staging.parent.mkdir(parents=True, exist_ok=True)
                staging.write_text(html, encoding="utf-8")
                staged[index] = staging
            if staged:
                browser = MockupBrowserFactory(list(staged.values()), driver, self.browser_path).create()
                asyncio.run(browser.execute())
                for index, render in zip(staged, browser.renders, strict=True):
                    mockup, _ = items[index]
                    if not render.is_clean:
                        unclean[index] = "; ".join(
                            render.console_errors + render.failed_requests + render.blocked_requests
                        )
                        continue
                    try:
                        file.write(self.root / mockup.path, stamped[index])
                    except SESpecMockupUnwritable:
                        results[index] = self._result(mockup, MockupOutcome.FAILED, "The file cannot be written.")
                        continue
                    outcome = MockupOutcome.SKELETON if skeleton else MockupOutcome.WRITTEN
                    results[index] = self._result(mockup, outcome)
        finally:
            for staging in staged.values():
                file.remove(staging)
        return unclean

    def _routing(self, config: HarnessConfig) -> AgentRouting:
        """Build the routing of the agents, onto the adapter given when there is one.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            AgentRouting: The routing, whose every tool of ``ai-tools`` is the adapter given, if any.
        """
        if self.adapter is None:
            self.logger.debug("Routing to the configured tools.")
            return AgentRouting(config)
        self.logger.debug("Routing to the adapter given.")
        return AgentRouting(config, adapters={name: self.adapter for name in AgentRouting(config).tool_names()})

    def _has_tool(self, routing: AgentRouting) -> bool:
        """Tell whether an AI tool is configured.

        Args:
            routing (AgentRouting): The routing of the agents.

        Returns:
            bool: False when the default tool cannot be found.
        """
        try:
            routing.default_adapter()
        except SERoutingError as error:
            self.logger.debug("No AI tool is configured: %s.", type(error).__name__)
            return False
        return True

    def _draw(
        self,
        config: HarnessConfig,
        generation: MockupGeneration,
        items: Sequence[Tuple[Mockup, ScreenState]],
        indexes: Sequence[int],
        results: Dict[int, MockupResult],
    ) -> Dict[int, str]:
        """Have the agents draw some mock-ups, in parallel.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            generation (MockupGeneration): The call of the agent.
            items (Sequence[Tuple[Mockup, ScreenState]]): Every mock-up with its state.
            indexes (Sequence[int]): The mock-ups to draw.
            results (Dict[int, MockupResult]): The results so far, by index, where a failed agent is recorded.

        Returns:
            Dict[int, str]: The HTML of each mock-up that was drawn, by index.
        """
        briefs = self._briefs(config, generation, items, indexes)
        answers = asyncio.run(self._draw_all(self._limit(config), generation, items, briefs))
        drawn: Dict[int, str] = {}
        for index, html in answers.items():
            if html is None:
                results[index] = self._result(
                    items[index][0], MockupOutcome.FAILED, "The agent failed. The old file is kept."
                )
            else:
                drawn[index] = html
        self.logger.debug("Drew %d of %d mock-ups.", len(drawn), len(answers))
        return drawn

    async def _draw_one(
        self,
        semaphore: asyncio.Semaphore,
        generation: MockupGeneration,
        mockup: Mockup,
        brief: str,
    ) -> Optional[str]:
        """Run one agent once a slot is free.

        Args:
            semaphore (asyncio.Semaphore): The slots of the agents.
            generation (MockupGeneration): The call of the agent.
            mockup (Mockup): The mock-up to draw.
            brief (str): The filled brief.

        Returns:
            Optional[str]: The HTML, or ``None`` when the agent failed.
        """
        async with semaphore:
            self.logger.debug("An agent starts for %s.", mockup.screen)
            try:
                return await generation.generate(mockup, brief)
            except SESpecMockupAgentFailed:
                self.logger.warning("The agent of %s failed.", mockup.screen)
                return None

    async def _draw_all(
        self,
        limit: int,
        generation: MockupGeneration,
        items: Sequence[Tuple[Mockup, ScreenState]],
        briefs: Dict[int, str],
    ) -> Dict[int, Optional[str]]:
        """Run the agents in parallel, up to ``limit`` at once.

        Args:
            limit (int): The most agents that run at once.
            generation (MockupGeneration): The call of the agent.
            items (Sequence[Tuple[Mockup, ScreenState]]): Every mock-up with its state.
            briefs (Dict[int, str]): The brief of each mock-up to draw, by index.

        Returns:
            Dict[int, Optional[str]]: The HTML of each, by index, ``None`` for a failed agent.
        """
        semaphore = asyncio.Semaphore(limit)
        indexes = list(briefs)
        answers = await asyncio.gather(
            *(self._draw_one(semaphore, generation, items[index][0], briefs[index]) for index in indexes)
        )
        self.logger.debug("Ran %d agents.", len(indexes))
        return dict(zip(indexes, answers, strict=True))

    ############################
    # Publicly Exposed Methods #
    ############################

    def generated_by(self) -> str:
        """Name what generates the files.

        Returns:
            str: The command and the engine version.
        """
        return f"{self.COMMAND} (hscaffold {self.engine_version})"

    def mockups_folder(self, config: HarnessConfig) -> str:
        """Give the mock-ups folder.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            str: ``gui.mockups.folder`` when set, else the default below the specifications folder.
        """
        if config.gui is not None and config.gui.mockups is not None and config.gui.mockups.folder:
            self.logger.debug("The mock-ups folder is set in harness.yaml.")
            return config.gui.mockups.folder
        return f"{self.folder}/{self.DEFAULT_MOCKUPS}"

    def targets(
        self, config: HarnessConfig, states: Sequence[ScreenState]
    ) -> Tuple[List[Tuple[Mockup, ScreenState]], List[str]]:
        """List the mock-ups to draw and the problems.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            states (Sequence[ScreenState]): The states of every screen.

        Returns:
            Tuple[List[Tuple[Mockup, ScreenState]], List[str]]: Each mock-up with its state, and the problems as
                ``<page>:<line>: <reason>``.
        """
        items: List[Tuple[Mockup, ScreenState]] = []
        problems: List[str] = []
        folder = self.mockups_folder(config)
        sources = MockupSources(self.root)
        for state in states:
            if not self._is_wanted(state):
                continue
            interface = self._interface_of(config, state)
            if interface is None:
                problems.append(f"{state.page}:{state.line}: The screen {state.screen} has no interface.")
                continue
            if self.interface is not None and interface.name.lower() != self.interface.lower():
                continue
            names = [device.name for device in interface.devices]
            for persona in self._personas(state):
                for device in state.devices:
                    if device not in names:
                        problems.append(
                            f"{state.page}:{state.line}: The interface {interface.name} has no device {device}."
                        )
                        continue
                    where = f"{persona.lower()}/" if persona else ""
                    stem = Path(state.page).stem
                    path = f"{folder}/{state.owner}/states/{where}{stem}-{state.state}-{device}.html"
                    fingerprint = sources.fingerprint(sources.paths(state, persona, interface.design_tokens))
                    mockup = Mockup(
                        path=path,
                        screen=state.screen,
                        state=state.state,
                        interface=interface.name,
                        device=device,
                        persona=persona,
                        sources=fingerprint,
                        generated_by=self.generated_by(),
                    )
                    items.append((mockup, state))
        self.logger.debug("Found %d mock-ups to consider and %d problems.", len(items), len(problems))
        return items, problems

    def mockups(self) -> ExitCode:
        """Generate, check and write the mock-up of every screen state.

        Returns:
            ExitCode: ``FAILURE`` when a mock-up failed, else ``SUCCESS``.

        Raises:
            SELifecycleConfigRefused: When ``harness.yaml`` cannot be used.
            SESpecModuleOff: When ``modules.specs`` is false.
            SESpecFolderInvalid: When the folder is not a folder below the project root.
            SESpecMockupBrowserMissing: When no browser can be launched.
            SECaptureDriverUnknownError: When no installed package registers the capture driver.
            SECaptureDriverUnloadableError: When the capture driver cannot be loaded.
        """
        config = self._spec_config()
        gui = config.gui
        if gui is None or not gui.is_declared:
            self.logger.info("No graphical interface is declared, so there are no mock-ups.")
            self.console.write(self.OFF_MESSAGE)
            return ExitCode.SUCCESS
        self.folder = self._normalised_folder(self.folder)
        lookup = CaptureDriver(self.registry)
        driver = lookup.resolve(lookup.chosen(gui))
        asyncio.run(MockupBrowserFactory([], driver, self.browser_path).create().execute())
        states, problems = ScreenStateReader(self.root, self.folder).states(gui.states)
        items, found = self.targets(config, states)
        problems.extend(found)
        routing = self._routing(config)
        generation = MockupGeneration(self.root, config, routing=routing)
        has_tool = self._has_tool(routing)
        results: Dict[int, MockupResult] = {}
        pending: List[int] = []
        for index, (mockup, _) in enumerate(items):
            if self._is_fresh(mockup, has_tool):
                results[index] = self._result(mockup, MockupOutcome.KEPT)
            else:
                pending.append(index)
        if not has_tool:
            self.logger.debug("No AI tool is available, so %d skeletons are drawn.", len(pending))
            stamped = self._stamped(self._skeletons(config, items, pending), items, True)
            self._fail_all(results, items, self._settle(stamped, items, results, True, driver))
        else:
            drawn = self._draw(config, generation, items, pending, results)
            unclean = self._settle(self._stamped(drawn, items, False), items, results, False, driver)
            if unclean:
                self.logger.debug("Drawing %d unclean mock-ups once more.", len(unclean))
                again = self._draw(config, generation, items, list(unclean), results)
                second = self._settle(self._stamped(again, items, False), items, results, False, driver)
                self._fail_all(results, items, second)
        ordered = [results[index] for index in sorted(results)]
        MockupReport(self.console).write_results(ordered, problems, self.report_format)
        failed = any(item.outcome == MockupOutcome.FAILED for item in ordered)
        self.logger.info("Handled %d mock-ups, %d skipped screens.", len(ordered), len(problems))
        return ExitCode.FAILURE if failed else ExitCode.SUCCESS

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from re import match
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.module.adoption.screen.draft.enums import DraftOutcome
from hscaffold.model.module.adoption.screen.draft.finding.finding import DraftFinding
from hscaffold.model.module.adoption.screen.draft.record.entry.entry import DraftEntry
from hscaffold.model.module.adoption.screen.draft.result.result import DraftResult
from hscaffold.model.module.adoption.screen.found.found import FoundScreen
from hscaffold.model.module.adoption.screen.inventory.inventory import ScreenInventory
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.page.request import SpecPageRequest
from hscaffold.model.module.spec.screenshot.manifest.entry.entry import ScreenshotEntry
from hscaffold.module.adoption.screen.coverage.coverage import ScreenCoverage
from hscaffold.module.adoption.screen.spec.agent.agent import DrawingAgent
from hscaffold.module.adoption.screen.spec.brief.brief import DrawingBrief
from hscaffold.module.adoption.screen.spec.check.check import DraftCheck
from hscaffold.module.adoption.screen.spec.exception import (
    SEDrawingAgentFailedError,
    SEDrawingInputMissingError,
    SEDrawingWriteRefusedError,
)
from hscaffold.module.adoption.screen.spec.page.page import DrawnPage
from hscaffold.module.adoption.screen.spec.record.record import DraftRecordFile
from hscaffold.module.adoption.screen.spec.report.report import DrawingReport
from hscaffold.module.adoption.screen.spec.source.source import DrawingSource
from hscaffold.module.spec.coverage.file.file import SpecCoverageFile
from hscaffold.module.spec.page.creation import SpecPageCreation
from hscaffold.module.spec.page.id.id import SpecIdAllocator
from hscaffold.module.spec.page.kind.kind import SpecKindCatalog
from hscaffold.module.spec.screen.screen import SpecScreenTemplate


class ScreenDrawing:
    """Draw one screen specification per screen of an existing application (UC-F10-08).

    Attributes:
        TITLE (ClassVar[str]): The title of a new page.
        TASK_PREFIX (ClassVar[str]): The start of the identifier of an agent task.
        RETRIES (ClassVar[int]): The times a draft with problems is asked again.
        PROPOSALS_FOLDER (ClassVar[str]): The folder of the proposals, inside the retro-specs folder.
        root (Path): The absolute folder of the adopted project.
        console (TerminalConsole): The console the command writes through.
        adapter (Optional[AiToolAdapter]): The AI tool to use, or ``None`` for the first one of project scope.
        lookup (Optional[AdapterLookup]): The loader of the adapters.
        results (List[DraftResult]): One result per screen, empty until ``draw_screens`` returns.
        proposals (Dict[str, str]): The root-relative path of each proposal written, by the path of its page.
        logger (Logger): Logger instance.

    Notes:
        - **Every screen is drawn before anything is written**, so that a refused write of an agent changes no file.
        - A page that was already drawn is never changed: its new draft is a proposal outside the specifications.
        - A project that declares no graphical interface, one with no ``harness.yaml`` included, is left alone
          (BR-F10-01).
        - **No brief, draft or page text is logged**, only routes, outcomes and counts.
    """

    TITLE: ClassVar[str] = "{interface} screen {route}"
    TASK_PREFIX: ClassVar[str] = "screen-spec-"
    RETRIES: ClassVar[int] = 1
    PROPOSALS_FOLDER: ClassVar[str] = "screen-proposals"

    def __init__(
        self,
        root: Path,
        console: TerminalConsole,
        adapter: Optional[AiToolAdapter] = None,
        lookup: Optional[AdapterLookup] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the drawing, without reading anything.

        Args:
            root (Path): The absolute folder of the adopted project.
            console (TerminalConsole): The console the command writes through.
            adapter (Optional[AiToolAdapter]): The AI tool to use, the first one of project scope when ``None``.
            lookup (Optional[AdapterLookup]): The loader of the adapters, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.root = root
        self.console = console
        self.adapter = adapter
        self.lookup = lookup
        self.results: List[DraftResult] = []
        self.proposals: Dict[str, str] = {}
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _template(self, config: HarnessConfig, folder: str) -> str:
        """Give the text of the screen page template, as the page creation reads it.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            folder (str): The specifications folder.

        Returns:
            str: The template text.
        """
        screens = SpecScreenTemplate()
        kind = screens.kind_for(SpecKindCatalog().find(SpecScreenTemplate.KIND_CODE), None, config)
        self.logger.debug("Reading the screen page template.")
        return screens.text(self.root, folder, kind, config)

    def _creation(self) -> SpecPageCreation:
        """Give the flow that creates the pages of the project.

        Returns:
            SpecPageCreation: The flow.
        """
        return SpecPageCreation(ScopeRoots(project=self.root, home=Path.home()), console=self.console)

    def _check_folders(self, config: HarnessConfig, owners: Sequence[str]) -> None:
        """Refuse an owner with no screens folder before any agent runs or any file is written.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            owners (Sequence[str]): The owners of the screens.

        Raises:
            SESpecOwnerFolderMissing: When the folder of an owner is missing.
        """
        creation = self._creation()
        kind = creation.screen.kind_for(creation.catalog.find(SpecScreenTemplate.KIND_CODE), None, config)
        for owner in sorted(set(owners)):
            creation.owner_folder(kind, owner)
        self.logger.debug("Checked the screens folders of %d screens.", len(owners))

    def _page_id(self, page: str) -> Optional[str]:
        """Read the ID of a screen page from its name.

        Args:
            page (str): The root-relative path of the page.

        Returns:
            Optional[str]: The ID text, ``None`` when the name starts with none.
        """
        name = Path(page).name
        owner = name.split("-")[1].upper() if name.count("-") > 1 else ""
        spec_id = SpecIdAllocator().parse(name, SpecKindCatalog().find(SpecScreenTemplate.KIND_CODE), owner)
        self.logger.debug("Read the ID of %s.", name)
        return spec_id.text if spec_id is not None else None

    def _result(
        self,
        screen: FoundScreen,
        outcome: DraftOutcome,
        page: Optional[str] = None,
        waiting_items: int = 0,
        findings: Optional[List[DraftFinding]] = None,
    ) -> DraftResult:
        """Build the result of one screen.

        Args:
            screen (FoundScreen): The screen.
            outcome (DraftOutcome): What the drawing did.
            page (Optional[str]): The root-relative path of the page.
            waiting_items (int): The statements that wait for confirmation.
            findings (Optional[List[DraftFinding]]): The refused statements.

        Returns:
            DraftResult: The result.
        """
        self.logger.info("The screen %s is %s.", screen.route, outcome.value)
        return DraftResult(
            interface=screen.interface,
            route=screen.route,
            outcome=outcome,
            page=page,
            waiting_items=waiting_items,
            findings=findings or [],
        )

    def _write(
        self,
        inventory: ScreenInventory,
        interfaces: Sequence[InterfaceConfig],
        retro: str,
        drafts: Sequence[Tuple[int, str, str, str]],
        results: List[DraftResult],
        skeleton: bool,
    ) -> None:
        """Write the coverage rows, then the page, the coverage cell and the record entry of each draft.

        Args:
            inventory (ScreenInventory): The screens found.
            interfaces (Sequence[InterfaceConfig]): The configured interfaces.
            retro (str): The retro-specs folder.
            drafts (Sequence[Tuple[int, str, str, str]]): The index of the result, the owner, the body and the digest
                of each drawn screen.
            results (List[DraftResult]): The results, whose drafted items are replaced.
            skeleton (bool): Whether the bodies are skeletons.

        Notes:
            - The record entry is written last, so that a screen left half written is drawn again.
        """
        records = DraftRecordFile(self.root, retro)
        drawn = DrawnPage()
        files = TextFile()
        ScreenCoverage(self.root, retro).write(inventory, interfaces)
        for index, owner, body, digest in drafts:
            result = results[index]
            record = records.read()
            entry = record.entry(result.interface, result.route)
            if entry is not None and (self.root / entry.page).is_file():
                page = entry.page
                target = drawn.proposal_of(self.root / page, self.root / retro / self.PROPOSALS_FOLDER)
                self.proposals[page] = target.relative_to(self.root).as_posix()
                text = drawn.assemble(files.read(self.root / page), body)
                outcome = DraftOutcome.PROPOSAL
                page_id = self._page_id(page)
            else:
                title = self.TITLE.format(interface=result.interface, route=result.route)
                request = SpecPageRequest(kind=SpecScreenTemplate.KIND_CODE, owner=owner, title=title)
                page_id, page = self._creation().create_all([request])[0]
                target = self.root / page
                text = drawn.assemble(files.read(target), body)
                outcome = DraftOutcome.SKELETON if skeleton else DraftOutcome.WRITTEN
            files.replace_text(target, text)
            if page_id is not None:
                SpecCoverageFile(self.root, retro, owner).cover(
                    CodeItemKind.SCREEN, result.route + ScreenCoverage.PROPOSED, page_id
                )
            new_entry = DraftEntry(
                interface=result.interface, route=result.route, page=page, digest=digest, skeleton=skeleton
            )
            records.write(record.with_entry(new_entry))
            results[index] = result.model_copy(
                update={"outcome": outcome, "page": page, "waiting_items": drawn.waiting_count(text)}
            )
        self.logger.info("Wrote %d screen specifications.", len(drafts))

    async def _agent_body(
        self,
        agent: DrawingAgent,
        config: HarnessConfig,
        screen: FoundScreen,
        shots: Sequence[ScreenshotEntry],
        template: str,
    ) -> Tuple[str, List[DraftFinding]]:
        """Ask an agent for the body of a screen, again while it has problems and retries are left.

        Args:
            agent (DrawingAgent): The caller of the agent.
            config (HarnessConfig): The validated ``harness.yaml``.
            screen (FoundScreen): The screen, with every state it was seen in.
            shots (Sequence[ScreenshotEntry]): The screenshots of the screen.
            template (str): The text of the screen template.

        Returns:
            Tuple[str, List[DraftFinding]]: The body and its findings, none when it may be written.

        Raises:
            SEDrawingAgentFailedError: When the first run fails.
            SEDrawingWriteRefusedError: When a project file changed during a run.
        """
        briefs = DrawingBrief()
        check = DraftCheck(self.root)
        files = [screen.file] if screen.file else []
        brief = briefs.drawing_brief(screen, files, [shot.path for shot in shots], template)
        slug = self._creation().slug(f"{screen.interface} {screen.route}")
        task_id = f"{self.TASK_PREFIX}{slug}"
        body = DrawnPage().body_of(await agent.draw(config, task_id, brief))
        findings = check.problems(body, template, screen.states)
        for _ in range(self.RETRIES):
            if not findings:
                break
            self.logger.warning("Asking again for %s after %d findings.", screen.route, len(findings))
            try:
                page = await agent.draw(config, task_id, briefs.retry_brief(brief, findings))
            except SEDrawingAgentFailedError as error:
                self.logger.warning("The retry of %s failed: %s.", screen.route, type(error).__name__)
                break
            body = DrawnPage().body_of(page)
            findings = check.problems(body, template, screen.states)
        self.logger.debug("Drew %s with %d findings.", screen.route, len(findings))
        return body, findings

    ############################
    # Publicly Exposed Methods #
    ############################

    def owner_of(self, interface: InterfaceConfig) -> Optional[str]:
        """Give the owner of the screen pages of an interface.

        Args:
            interface (InterfaceConfig): The interface.

        Returns:
            Optional[str]: ``screens-owner`` when it is a capability or a technical capability, else ``None``.
        """
        owner = interface.screens_owner
        if owner is not None and match(SpecPageCreation.OWNER_PATTERN, owner):
            return owner
        self.logger.debug("The interface %s names no owner of screen pages.", interface.name)
        return None

    async def draw_screens(self) -> ExitCode:
        """Draw every screen of the inventory, then write what may be written and report it.

        Returns:
            ExitCode: ``SUCCESS``, ``FAILURE`` when a page or a write of an agent is refused, or ``USAGE`` when the
                inventory or the screenshots are missing.

        Raises:
            SESpecOwnerFolderMissing: When an owner has no screens folder.
            SEDrawingRecordUnreadableError: When the record of the drawing cannot be read or written.
        """
        source = DrawingSource(self.root)
        interfaces = source.interfaces()
        if not interfaces:
            self.logger.info("No graphical interface is declared, so no screen is drawn.")
            return ExitCode.SUCCESS
        try:
            config = source.config()
            inventory = source.inventory()
            manifest = source.manifest_entries()
        except SEDrawingInputMissingError as error:
            self.logger.warning("An input of the drawing is missing: %s.", type(error).__name__)
            self.console.line(LineKind.FAILED, error.cause)
            self.console.line(LineKind.NEXT_STEP, error.action)
            return error.exit_code
        owners = {item.name: self.owner_of(item) for item in interfaces}
        retro = source.retro_folder()
        template = self._template(config, source.specs_folder())
        self._check_folders(config, [owner for item in inventory.screens if (owner := owners.get(item.interface))])
        routing = (
            AgentRouting(config, adapters={AgentRouting(config).tool_for(AgentKind.SCREEN_DRAWER): self.adapter})
            if self.adapter
            else AgentRouting(config, lookup=self.lookup)
        )
        agent = DrawingAgent(self.root, routing)
        adapter = agent.drawing_tool(config)
        skeleton = adapter is None
        records = DraftRecordFile(self.root, retro)
        record = records.read()
        drawn = DrawnPage()
        results: List[DraftResult] = []
        drafts: List[Tuple[int, str, str, str]] = []
        for screen in inventory.screens:
            owner = owners.get(screen.interface)
            if owner is None:
                results.append(self._result(screen, DraftOutcome.UNOWNED))
                continue
            shots = source.entries_of(screen, manifest)
            paths = [self.root / path for path in [*([screen.file] if screen.file else []), *(s.path for s in shots)]]
            digest = records.digest(paths, template)
            entry = record.entry(screen.interface, screen.route)
            if (
                entry is not None
                and entry.digest == digest
                and entry.skeleton == skeleton
                and (self.root / entry.page).is_file()
            ):
                waiting = drawn.waiting_count(TextFile().read(self.root / entry.page))
                results.append(self._result(screen, DraftOutcome.UNCHANGED, entry.page, waiting))
                continue
            states = sorted({*screen.states, *(shot.state for shot in shots)})
            seen = screen.model_copy(update={"states": states})
            try:
                if adapter is None:
                    body = drawn.skeleton_body(template, seen, shots)
                    findings = DraftCheck(self.root).problems(body, template, states)
                else:
                    body, findings = await self._agent_body(agent, config, seen, shots, template)
            except SEDrawingWriteRefusedError as error:
                self.logger.warning("A write of an agent is refused: %s.", type(error).__name__)
                self.console.line(LineKind.FAILED, error.cause)
                self.console.line(LineKind.NEXT_STEP, error.action)
                return ExitCode.FAILURE
            except SEDrawingAgentFailedError as error:
                self.logger.warning("The agent of %s failed: %s.", screen.route, type(error).__name__)
                self.console.line(LineKind.WARNING, error.cause)
                results.append(self._result(screen, DraftOutcome.REFUSED))
                continue
            if findings:
                results.append(self._result(screen, DraftOutcome.REFUSED, findings=findings))
                continue
            drafts.append((len(results), owner, body, digest))
            results.append(self._result(screen, DraftOutcome.SKELETON if skeleton else DraftOutcome.WRITTEN))
        if drafts:
            self._write(inventory, interfaces, retro, drafts, results, skeleton)
        self.results = results
        DrawingReport(self.console).print_results(results, agent_needed=skeleton, proposals=self.proposals)
        refused = any(result.outcome == DraftOutcome.REFUSED for result in results)
        self.logger.info("Drew %d screens.", len(results))
        return ExitCode.FAILURE if refused else ExitCode.SUCCESS

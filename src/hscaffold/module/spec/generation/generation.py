from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence

# First-party imports
from hscaffold.core.exception.base_exceptions import SEException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.orchestrator.routing.exception import SERoutingError
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic
from hscaffold.model.module.spec.check.enums import SpecReportFormat
from hscaffold.model.module.spec.generation.item.item import GenerationItem
from hscaffold.model.module.spec.generation.ledger.entry.entry import GenerationEntry
from hscaffold.model.module.spec.generation.ledger.ledger import GenerationLedger
from hscaffold.model.module.spec.generation.verdict.verdict import GenerationVerdict
from hscaffold.model.module.spec.page.request import SpecPageRequest
from hscaffold.module.setup.interview.record.record import InterviewRecordFile
from hscaffold.module.spec.check.check import SpecCheck
from hscaffold.module.spec.flow import SpecFlow
from hscaffold.module.spec.generation.agent.agent import GenerationAgents
from hscaffold.module.spec.generation.exception import (
    SESpecGenerationCheckFailed,
    SESpecGenerationPageRefused,
    SESpecGenerationToolMissing,
)
from hscaffold.module.spec.generation.item.item import GenerationItems
from hscaffold.module.spec.generation.ledger.ledger import GenerationLedgerFile
from hscaffold.module.spec.generation.report.report import GenerationReport
from hscaffold.module.spec.generation.source.source import GenerationSource
from hscaffold.module.spec.page.creation import SpecPageCreation
from hscaffold.module.spec.page.id.id import SpecIdAllocator


class SpecGeneration(SpecFlow):
    """Generate the specifications from the confirmed interview record.

    Attributes:
        COMMAND (ClassVar[str]): The command the flow runs for.
        TICKET (ClassVar[str]): The name of the run's worktrees and hand-offs.
        TRIES_MAX (ClassVar[int]): The most tries one topic gets.
        EXTRA_PREFIX (ClassVar[str]): The start of the item id of a further page a writer made.
        MISSING_ACTION (ClassVar[str]): What to do when no AI tool is configured.
        record (Optional[str]): The path of the record as given, or ``None`` for the default one.
        adapter (Optional[AiToolAdapter]): The AI tool to use, the first configured one when ``None``.
        logger (Logger): The logger of the flow.

    Notes:
        - Every rule lives in the classes this flow calls, it only orchestrates them.
        - **No answer, brief or statement is ever logged**, only ids, paths and counts.
        - Nothing is written before the record and the tool are accepted, and the record is never written.
        - A failed run keeps every page written and the ledger of what was accepted.
        - **A further page a writer makes is reviewed and checked like a listed one**, and the ledger lists it, so that
          the next run updates it rather than makes a second one (AC4).
    """

    COMMAND: ClassVar[str] = "hscaffold spec generate"
    TICKET: ClassVar[str] = "spec-generation"
    TRIES_MAX: ClassVar[int] = 3
    EXTRA_PREFIX: ClassVar[str] = "page:"
    MISSING_ACTION: ClassVar[str] = "Add an AI tool to ai-tools in harness.yaml, then run the command again."

    def __init__(
        self,
        roots: ScopeRoots,
        record: Optional[str] = None,
        folder: Optional[str] = None,
        adapter: Optional[AiToolAdapter] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The root folder of each scope, the project one is used.
            record (Optional[str]): The path of the record, relative to the project root or absolute.
            folder (Optional[str]): The specifications folder, ``docs/specs`` when ``None``.
            adapter (Optional[AiToolAdapter]): The AI tool to use, the first configured one when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(roots, folder, console)
        self.logger = logger if logger else getLogger(__name__)
        self.record = record
        self.adapter = adapter

    ############################
    # Internal Helpers Methods #
    ############################

    def _record_path(self) -> Path:
        """Give the file of the record.

        Returns:
            Path: The path given, below the project root when it is relative, else the default record.
        """
        text = self.record if self.record else InterviewRecordFile.RECORD_PATH
        path = Path(text)
        self.logger.debug("The record is read from %s.", text)
        return path if path.is_absolute() else self.root / path

    def _record_text(self, path: Path) -> str:
        """Give the path of the record as the ledger and the briefs write it.

        Args:
            path (Path): The file of the record.

        Returns:
            str: The posix path relative to the project root, the absolute posix path outside it.
        """
        try:
            text = path.relative_to(self.root).as_posix()
        except ValueError:
            self.logger.debug("The record is outside the project root.")
            text = path.as_posix()
        return text

    def _routing(self, config: HarnessConfig) -> AgentRouting:
        """Route the agent calls, to the AI tool given when there is one.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            AgentRouting: The routing of the configuration, every tool of ``ai-tools`` served by the adapter given.
        """
        if self.adapter is None:
            self.logger.debug("The calls run on the configured tools.")
            return AgentRouting(config)
        self.logger.debug("The calls run on the adapter given.")
        return AgentRouting(config, adapters={name: self.adapter for name in AgentRouting(config).tool_names()})

    def _check_tool(self, routing: AgentRouting) -> None:
        """Refuse the run when no AI tool can be used.

        Args:
            routing (AgentRouting): The routing of the agent calls.

        Raises:
            SESpecGenerationToolMissing: When no AI tool is configured.
        """
        try:
            routing.default_adapter()
        except SERoutingError as error:
            self.logger.error("No AI tool is configured: %s.", type(error).__name__)
            raise SESpecGenerationToolMissing(
                "No AI coding tool is configured in the ai-tools setting of harness.yaml.", self.MISSING_ACTION
            ) from error
        self.logger.debug("An AI tool is configured.")

    def _save(self, specs_dir: Path, record: str, entries: Dict[str, GenerationEntry]) -> None:
        """Write the ledger of the entries.

        Args:
            specs_dir (Path): The specifications folder.
            record (str): The path of the record, as the ledger holds it.
            entries (Dict[str, GenerationEntry]): The entries, by item id.

        Raises:
            SESpecGenerationLedgerUnwritable: When the ledger cannot be written.
        """
        ledger = GenerationLedger(record=record, entries=list(entries.values()))
        written = GenerationLedgerFile().write(specs_dir, ledger)
        self.logger.debug("The ledger of %d entries was written: %s.", len(entries), written)

    def _create(
        self,
        specs_dir: Path,
        record: str,
        pending: Sequence[GenerationItem],
        ledger: GenerationLedger,
        entries: Dict[str, GenerationEntry],
    ) -> List[GenerationEntry]:
        """Create, in one call, the page of each pending item that has none, and write the ledger.

        Args:
            specs_dir (Path): The specifications folder.
            record (str): The path of the record, as the ledger holds it.
            pending (Sequence[GenerationItem]): The items to generate.
            ledger (GenerationLedger): The ledger read.
            entries (Dict[str, GenerationEntry]): The entries, by item id, completed here.

        Returns:
            List[GenerationEntry]: The entries of the pages made.
        """
        fresh = [item for item in pending if ledger.entry(item.item_id) is None]
        if not fresh:
            self.logger.debug("Every pending item has its page.")
            return []
        requests = [SpecPageRequest(kind=item.kind.value, owner=None, title=item.title) for item in fresh]
        made = SpecPageCreation(self.roots, self.folder).create_all(requests)
        created: List[GenerationEntry] = []
        for item, (spec_id, path) in zip(fresh, made, strict=True):
            entry = GenerationEntry(item_id=item.item_id, spec_id=spec_id, path=path, digest=None)
            entries[item.item_id] = entry
            created.append(entry)
        self._save(specs_dir, record, entries)
        self.logger.info("Created %d pages.", len(created))
        return created

    def _relative(self, path: str) -> str:
        """Give the path of a page below the specifications folder.

        Args:
            path (str): The posix path of a page, relative to the project root or to the folder.

        Returns:
            str: The posix path relative to the specifications folder.
        """
        return path.removeprefix(f"{self.folder}/")

    def _extras(
        self,
        integrated: Sequence[str],
        pages: Sequence[GenerationEntry],
        extras: Dict[str, GenerationEntry],
        made: Dict[str, GenerationEntry],
    ) -> None:
        """Record the pages a writer made or changed beyond the pages of the ledger.

        Args:
            integrated (Sequence[str]): The paths the writer's hand-off integrated.
            pages (Sequence[GenerationEntry]): The pages of the ledger, whichever their topic.
            extras (Dict[str, GenerationEntry]): The further pages known, by path, completed here.
            made (Dict[str, GenerationEntry]): The further pages of this topic's run, by path, completed here.
        """
        listed = {self._relative(page.path) for page in pages}
        names = (SpecPageCreation.README, SpecIdAllocator.RECORD_NAME)
        fresh = [
            path
            for path in integrated
            if path.endswith(".md") and Path(path).name not in names and self._relative(path) not in listed
        ]
        if not fresh:
            self.logger.debug("The writer made no further page.")
            return
        tree = SpecCheck(self.roots, self.folder, console=self.console, report_format=SpecReportFormat.JSON).read()
        ids = {document.relative: spec_id for spec_id, documents in tree.by_id.items() for document in documents}
        for path in fresh:
            known = extras.get(path)
            if known is None:
                spec_id = ids.get(self._relative(path), Path(path).stem.replace(" ", "-"))
                known = GenerationEntry(item_id=f"{self.EXTRA_PREFIX}{path}", spec_id=spec_id, path=path, digest=None)
            extras[path] = known
            made[path] = known
        self.logger.info("The writer made or changed %d further pages.", len(fresh))

    def _remember(
        self,
        specs_dir: Path,
        record: str,
        made: Dict[str, GenerationEntry],
        entries: Dict[str, GenerationEntry],
        accepted: bool,
    ) -> None:
        """Write the further pages of a topic in the ledger.

        Args:
            specs_dir (Path): The specifications folder.
            record (str): The path of the record, as the ledger holds it.
            made (Dict[str, GenerationEntry]): The further pages of the topic's run, by path.
            entries (Dict[str, GenerationEntry]): The entries, by item id, completed here.
            accepted (bool): Whether the reviewers accepted them, which gives them their digest.
        """
        if not made:
            self.logger.debug("No further page to record.")
            return
        for entry in made.values():
            digest = None
            if accepted:
                if not (self.root / entry.path).is_file():
                    entries.pop(entry.item_id, None)
                    self.logger.warning("The further page %s is gone, so it is not recorded.", entry.path)
                    continue
                text = (self.root / entry.path).read_text(encoding="utf-8")
                digest = GenerationItems().digest(text)
            entries[entry.item_id] = entry.model_copy(update={"digest": digest})
        self._save(specs_dir, record, entries)
        self.logger.info("Recorded %d further pages, accepted %s.", len(made), accepted)

    def _findings(self, config: HarnessConfig, paths: Sequence[str]) -> Dict[str, List[str]]:
        """Collect the findings of the specification check on some pages.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            paths (Sequence[str]): The paths of the pages to judge.

        Returns:
            Dict[str, List[str]]: The findings as ``<line>: <message>``, by page path, for the pages with any.
        """
        check = SpecCheck(self.roots, self.folder, console=self.console, report_format=SpecReportFormat.JSON)
        found = check.findings(check.read(), config)
        by_path: Dict[str, List[str]] = {}
        for page in paths:
            texts = [
                f"{finding.line}: {finding.message}"
                for finding in found
                if f"{self.folder}/{finding.page}" == page or finding.page == page
            ]
            if texts:
                by_path[page] = texts
        self.logger.debug("The check found breaches on %d of %d pages.", len(by_path), len(paths))
        return by_path

    def _refuse(self, refused: Dict[str, List[str]], breaches: Dict[str, List[str]], report: GenerationReport) -> None:
        """Print what still stands after the last try and refuse the topic.

        Args:
            refused (Dict[str, List[str]]): The unsourced statements of each refused page, by path.
            breaches (Dict[str, List[str]]): The findings of each page, by path.
            report (GenerationReport): The report to print through.

        Raises:
            SESpecGenerationPageRefused: When a reviewer still refuses a page.
            SESpecGenerationCheckFailed: When a finding is still there.
        """
        for path, reasons in refused.items():
            report.write_refusal(path, reasons)
        for path, reasons in breaches.items():
            report.write_refusal(path, reasons)
        if refused:
            self.logger.error("%d pages are still refused after %d tries.", len(refused), self.TRIES_MAX)
            raise SESpecGenerationPageRefused(
                f"{len(refused)} pages are still refused by their reviewer after {self.TRIES_MAX} tries.",
                "Fix the statements listed in the record or the pages, then run the command again.",
            )
        self.logger.error("%d pages still have findings after %d tries.", len(breaches), self.TRIES_MAX)
        raise SESpecGenerationCheckFailed(
            f"{len(breaches)} pages still have findings after {self.TRIES_MAX} tries.",
            "Fix the findings listed, then run the command again.",
        )

    def _topic(
        self,
        agents: GenerationAgents,
        config: HarnessConfig,
        record_text: str,
        topic: InterviewTopic,
        pages: Sequence[GenerationEntry],
        others: Sequence[GenerationEntry],
        extras: Dict[str, GenerationEntry],
        made: Dict[str, GenerationEntry],
        report: GenerationReport,
    ) -> None:
        """Have the pages of one topic written and reviewed, up to ``TRIES_MAX`` tries.

        Args:
            agents (GenerationAgents): The calls of the agents.
            config (HarnessConfig): The validated ``harness.yaml``.
            record_text (str): The path of the record, as the briefs hold it.
            topic (InterviewTopic): The topic.
            pages (Sequence[GenerationEntry]): The pages of the topic.
            others (Sequence[GenerationEntry]): Every page of the ledger, which is no further page.
            extras (Dict[str, GenerationEntry]): The further pages known, by path, listed in the brief.
            made (Dict[str, GenerationEntry]): The further pages this run made or changed, by path, completed here,
                with every known further page that no reviewer has accepted yet.
            report (GenerationReport): The report to print through.

        Raises:
            SESpecGenerationPageRefused: When a reviewer still refuses a page after the last try.
            SESpecGenerationCheckFailed: When a finding is still there after the last try.
        """
        findings: List[str] = []
        refused: Dict[str, List[str]] = {}
        breaches: Dict[str, List[str]] = {}
        for path in sorted(extras):
            if extras[path].digest is None:
                made.setdefault(path, extras[path])
        for attempt in range(1, self.TRIES_MAX + 1):
            self.logger.debug("Try %d of the topic %s.", attempt, topic.id)
            listed = [*pages, *(extras[path] for path in sorted(extras) if path not in made)]
            listed.extend(made[path] for path in sorted(made))
            integrated = asyncio.run(self._write(agents, record_text, topic, listed, findings, attempt))
            self._extras(integrated, others, extras, made)
            reviewed = [*pages, *(made[path] for path in sorted(made))]
            verdicts = asyncio.run(self._review(agents, record_text, topic, reviewed, attempt))
            judged = [page.path for page in reviewed]
            judged.extend(path for path in integrated if path.endswith(".md") and path not in judged)
            breaches = self._findings(config, judged)
            refused = {verdict.path: list(verdict.unsourced) for verdict in verdicts if not verdict.accepted}
            if not refused and not breaches:
                self.logger.info("The topic %s is accepted at try %d.", topic.id, attempt)
                return
            findings = [f"{path}: {reason}" for path, reasons in {**breaches, **refused}.items() for reason in reasons]
            findings.extend(f"{path}: refused by the reviewer" for path in refused if not refused[path])
        self._refuse(refused, breaches, report)

    def _generate(self, report: GenerationReport) -> ExitCode:
        """Run every step of the generation.

        Args:
            report (GenerationReport): The report to print through.

        Returns:
            ExitCode: ``SUCCESS`` when every page is accepted or nothing was pending.

        Raises:
            SEException: When a step is refused or fails.
        """
        config = self._spec_config()
        self.folder = self._normalised_folder(self.folder)
        path = self._record_path()
        record_text = self._record_text(path)
        record = GenerationSource().read(path)
        routing = self._routing(config)
        self._check_tool(routing)
        agents = GenerationAgents(self.root, self.TICKET, config, routing=routing)
        maker = GenerationItems()
        specs_dir = self.root / self.folder
        ledger = GenerationLedgerFile().read(specs_dir, record_text)
        pending = maker.pending(maker.items(record), ledger)
        if not pending:
            report.write_nothing(record_text)
            return ExitCode.SUCCESS
        entries: Dict[str, GenerationEntry] = {entry.item_id: entry for entry in ledger.entries}
        extras = {entry.path: entry for entry in ledger.entries if entry.item_id.startswith(self.EXTRA_PREFIX)}
        gone = [page for page, entry in extras.items() if entry.digest is None and not (self.root / page).is_file()]
        if gone:
            for page in gone:
                entries.pop(extras.pop(page).item_id, None)
            self._save(specs_dir, record_text, entries)
            self.logger.info("Dropped %d refused further pages that were deleted.", len(gone))
        extras_ids = {entry.item_id for entry in extras.values()}
        further: Dict[str, GenerationEntry] = {}
        known = set(entries)
        created = self._create(specs_dir, record_text, pending, ledger, entries)
        ledger_pages = [entry for entry in entries.values() if entry.item_id not in extras_ids]
        updated = [entries[item.item_id] for item in pending if entries[item.item_id] not in created]
        topic_ids = list(dict.fromkeys(item.topic_id for item in pending))
        for topic_id in topic_ids:
            items = [item for item in pending if item.topic_id == topic_id]
            topic = record.topic(topic_id)
            if topic is None:
                self.logger.debug("The topic %s is not in the record.", topic_id)
                continue
            pages = [entries[item.item_id] for item in items]
            made: Dict[str, GenerationEntry] = {}
            accepted = False
            try:
                self._topic(agents, config, record_text, topic, pages, ledger_pages, extras, made, report)
                accepted = True
            finally:
                self._remember(specs_dir, record_text, made, entries, accepted)
            further.update({path: entry for path, entry in made.items() if entry.item_id not in known})
            extras.update({path: entries[entry.item_id] for path, entry in made.items()})
            for item in items:
                entries[item.item_id] = entries[item.item_id].model_copy(update={"digest": item.digest})
            self._save(specs_dir, record_text, entries)
        report.write_pages(created, updated, list(further.values()))
        report.write_proposed(record)
        self.logger.info("Generated %d pages, %d of them new.", len(pending), len(created))
        return ExitCode.SUCCESS

    async def _write(
        self,
        agents: GenerationAgents,
        record_text: str,
        topic: InterviewTopic,
        pages: Sequence[GenerationEntry],
        findings: Sequence[str],
        attempt: int,
    ) -> List[str]:
        """Run the writer of a topic.

        Args:
            agents (GenerationAgents): The calls of the agents.
            record_text (str): The path of the record.
            topic (InterviewTopic): The topic.
            pages (Sequence[GenerationEntry]): The pages to list in the brief.
            findings (Sequence[str]): The findings of the previous try.
            attempt (int): The number of the try, from 1.

        Returns:
            List[str]: The paths the writer's hand-off integrated.

        Raises:
            SESpecGenerationAgentFailed: When the agent fails.
        """
        brief = agents.writer_brief(record_text, topic, pages, findings)
        integrated = await agents.write(f"spec-writer-{topic.id.lower()}-{attempt}", brief, self.folder, record_text)
        self.logger.debug("The writer of the topic %s integrated %d files.", topic.id, len(integrated))
        return integrated

    async def _review(
        self,
        agents: GenerationAgents,
        record_text: str,
        topic: InterviewTopic,
        pages: Sequence[GenerationEntry],
        attempt: int,
    ) -> List[GenerationVerdict]:
        """Run the reviewer of each page, one after the other.

        Args:
            agents (GenerationAgents): The calls of the agents.
            record_text (str): The path of the record.
            topic (InterviewTopic): The topic.
            pages (Sequence[GenerationEntry]): The pages to review, the further ones included.
            attempt (int): The number of the try, from 1.

        Returns:
            List[GenerationVerdict]: The verdict of each page.

        Raises:
            SESpecGenerationAgentFailed: When an agent fails.
        """
        verdicts: List[GenerationVerdict] = []
        for page in pages:
            task = f"spec-reviewer-{page.spec_id.lower()}-{attempt}"
            review = agents.reviewer_brief(record_text, topic, page)
            verdicts.append(await agents.review(task, review, page.path))
        self.logger.debug("Ran %d reviewers for the topic %s.", len(verdicts), topic.id)
        return verdicts

    ############################
    # Publicly Exposed Methods #
    ############################

    def generate(self) -> ExitCode:
        """Generate the pages the confirmed record asks for.

        Returns:
            ExitCode: ``SUCCESS`` when every page is accepted or nothing was pending, the exit code of the error
                otherwise.

        Notes:
            - It works in the order of UC-F4-04 and writes nothing before the pages of the pending items are made.
            - An error is printed, its message first, and never raised.
        """
        report = GenerationReport(self.console)
        try:
            return self._generate(report)
        except SEException as error:
            self.logger.warning("The generation stopped on %s.", type(error).__name__)
            self.console.write(error.message)
            return error.exit_code

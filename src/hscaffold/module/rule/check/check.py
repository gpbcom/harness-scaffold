from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.enums import FindingKind, RuleSeverity
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.model.module.rule.registry.registry import EnforcementRegistry
from hscaffold.model.module.rule.report.report import RuleReport
from hscaffold.module.rule.budget.budget import RuleBudget
from hscaffold.module.rule.enforcer.enforcer import RuleEnforcer
from hscaffold.module.rule.enforcer.registry.file import EnforcementRegistryFile
from hscaffold.module.rule.exception import SERuleDefinitionUnreadableError, SERuleUnknownError
from hscaffold.module.rule.flow import RulesFlow
from hscaffold.module.rule.index.index import RuleIndexFile
from hscaffold.module.rule.index.page.page import RulePageFile
from hscaffold.module.rule.lesson.check.check import LessonCheck
from hscaffold.module.rule.pack.backlog.backlog import RuleBacklogFile
from hscaffold.module.rule.pack.check.check import RulePackCheck


class RuleCheck(RulesFlow):
    """The check that every rule has a page and an enforcer that is not only an agent's reading, and its report.

    Attributes:
        COMMAND (ClassVar[str]): The command the check runs for, named in the header of the report.
        EMPTY (ClassVar[str]): The last line when the index holds no rule.
        DONE (ClassVar[str]): The last line when every rule is enforced.
        FAILED (ClassVar[str]): The last line when the check found gaps.
        DONE_BUDGET (ClassVar[str]): The last line when every rule is enforced and the budget is kept.
        FAILED_BUDGET (ClassVar[str]): The last line when the check found gaps, the budget's included.
        ASK (ClassVar[str]): The verdict of a rule that has a question.
        QUESTION (ClassVar[str]): The end of the last line for one question.
        QUESTIONS (ClassVar[str]): The end of the last line for several questions.
        INDEX_KINDS (ClassVar[Tuple[FindingKind, ...]]): The kinds of finding listed under the index.
        PROOF_KINDS (ClassVar[Tuple[FindingKind, ...]]): The kinds of finding that name a file under the table.
        PACK_KINDS (ClassVar[Tuple[FindingKind, ...]]): The kinds of finding of the backlogs and the packs, which a
            verdict names once.
        LESSON_KINDS (ClassVar[Tuple[FindingKind, ...]]): The kinds of finding of the lessons page and of the lessons
            cited.
        LESSON_LINE (ClassVar[str]): The line of one finding about the lessons.
        BACKLOG_LEFT (ClassVar[str]): The line of a backlog of a rule that is a warning.
        BACKLOG_LEFT_ONE (ClassVar[str]): The same line for one file.
        HEADERS (ClassVar[Tuple[str, str, str]]): The column headers of the table.
        root (Path): The project root.
        console (TerminalConsole): The console the report is printed through.
        index (RuleIndexFile): The reader of the index.
        pages (RulePageFile): The reader of the pages and of the rule files.
        registry (EnforcementRegistryFile): The reader of the enforcement registry.
        text (TextFile): The reader of the files.
        enforcer (RuleEnforcer): The proof of each rule on its examples.
        budget (RuleBudget): The measure of the bytes every session loads.
        backlogs (RuleBacklogFile): The review of the backlogs of the rules.
        packs (RulePackCheck): The check of the rule packs.
        lessons (LessonCheck): The check of the lessons page and of the lessons cited.
        logger (Logger): The logger of the class.

    Notes:
        - A rule of today's format with no rule file gets a question, never a finding.
        - **The only file it writes is a backlog, to shrink it** (BR-F7-08), and questions never change the exit code,
          so a second run changes nothing. A project with no backlog and no pack gets its report and no file.
        - The pack and lesson findings are added only when every rule is checked, never for ``--only``.
        - ``inspect`` reads files only, and ``check`` then runs the provable enforcers on the examples.
        - Each file is read once per run, so that 200 rules stay fast.
        - Every verdict is a word, so that colour is never the only signal.
        - The table is written as padded lines, because the console's table has two columns only.
        - ``check`` measures the budget last, for the whole index only, and nothing switches it off.
        - ``inspect`` never measures the budget, so that ``rule enforce`` prints what it printed.
        - **No rule text is logged**, only paths, IDs and counts.
    """

    COMMAND: ClassVar[str] = "rule check"
    EMPTY: ClassVar[str] = "No rules in the index. Add one with hscaffold rule new."
    DONE: ClassVar[str] = "All {count} rules are enforced."
    FAILED: ClassVar[str] = "{rules} findings in rules, {index} in the index. Exit code 1."
    DONE_BUDGET: ClassVar[str] = "All {count} rules are enforced and within the budget."
    FAILED_BUDGET: ClassVar[str] = (
        "{rules} findings in rules, {index} in the index, {budget} in the budget. Exit code 1."
    )
    ASK: ClassVar[str] = "ASK no examples, add them?"
    QUESTION: ClassVar[str] = " 1 question."
    QUESTIONS: ClassVar[str] = " {count} questions."
    INDEX_KINDS: ClassVar[Tuple[FindingKind, ...]] = (
        FindingKind.STATEMENT_TOO_LONG,
        FindingKind.PAGE_UNLISTED,
        FindingKind.ENTRY_UNKNOWN,
    )
    PROOF_KINDS: ClassVar[Tuple[FindingKind, ...]] = (
        FindingKind.BROKEN_EXAMPLE_PASSES,
        FindingKind.CLEAN_EXAMPLE_FLAGGED,
        FindingKind.ENFORCER_UNRUNNABLE,
    )
    PACK_KINDS: ClassVar[Tuple[FindingKind, ...]] = (
        FindingKind.BACKLOG_OPEN,
        FindingKind.RULE_BROKEN,
        FindingKind.RULE_OFF_PRESENT,
        FindingKind.PACK_INVALID,
    )
    LESSON_KINDS: ClassVar[Tuple[FindingKind, ...]] = (
        FindingKind.ICON_MISSING,
        FindingKind.LESSON_CITATION_UNKNOWN,
        FindingKind.LESSON_ID_REPEATED,
        FindingKind.LESSON_PAGE_RESHAPED,
        FindingKind.LESSON_PAGE_UNREADABLE,
        FindingKind.LESSON_PART_MISSING,
        FindingKind.LESSON_PROOF_MISSING,
    )
    LESSON_LINE: ClassVar[str] = "Lesson  {file}: {kind}: {subject}  FAIL"
    BACKLOG_LEFT: ClassVar[str] = "Backlog  {rule}: {count} files left  warning"
    BACKLOG_LEFT_ONE: ClassVar[str] = "Backlog  {rule}: 1 file left  warning"
    HEADERS: ClassVar[Tuple[str, str, str]] = ("RULE", "ENFORCERS", "VERDICT")

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        index: Optional[RuleIndexFile] = None,
        pages: Optional[RulePageFile] = None,
        registry: Optional[EnforcementRegistryFile] = None,
        text: Optional[TextFile] = None,
        enforcer: Optional[RuleEnforcer] = None,
        budget: Optional[RuleBudget] = None,
        backlogs: Optional[RuleBacklogFile] = None,
        packs: Optional[RulePackCheck] = None,
        lessons: Optional[LessonCheck] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            index (Optional[RuleIndexFile]): The index reader, a new one when ``None``.
            pages (Optional[RulePageFile]): The page reader, a new one when ``None``.
            registry (Optional[EnforcementRegistryFile]): The registry reader, a new one when ``None``.
            text (Optional[TextFile]): The file reader, a new one when ``None``.
            enforcer (Optional[RuleEnforcer]): The proof to use, a new one when ``None``.
            budget (Optional[RuleBudget]): The budget measure, a new one when ``None``.
            backlogs (Optional[RuleBacklogFile]): The review of the backlogs, a new one when ``None``.
            packs (Optional[RulePackCheck]): The check of the packs, a new one when ``None``.
            lessons (Optional[LessonCheck]): The check of the lessons, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.text = text if text else TextFile()
        self.pages = pages if pages else RulePageFile(self.text)
        self.index = index if index else RuleIndexFile(root, self.console, self.pages, self.text)
        self.registry = registry if registry else EnforcementRegistryFile(self.text)
        self.enforcer = enforcer if enforcer else RuleEnforcer()
        self.budget = budget if budget else RuleBudget(root, self.console, text=self.text)
        self.backlogs = backlogs if backlogs else RuleBacklogFile(root, enforcer=self.enforcer, text=self.text)
        self.packs = packs if packs else RulePackCheck(root)
        self.lessons = lessons if lessons else LessonCheck(root)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _page_findings(self, entry: RuleEntry, settings: RulesConfig, listed: Set[str]) -> List[RuleFinding]:
        """Find the gaps of the page of one rule.

        Args:
            entry (RuleEntry): The rule.
            settings (RulesConfig): The settings of the rules.
            listed (Set[str]): The IDs of the pages that exist.

        Returns:
            List[RuleFinding]: The missing page, or its missing parts.
        """
        page = self.pages.page_path(self.project_path(settings.pages_dir), entry.id)
        relative = f"{settings.pages_dir}/{page.name}"
        if entry.id not in listed:
            self.logger.warning("The rule %s has no page.", entry.id)
            return [
                RuleFinding(
                    kind=FindingKind.PAGE_MISSING,
                    rule_id=entry.id,
                    subject=relative,
                    file=settings.index_path,
                    line=entry.line,
                )
            ]
        parts = self.pages.missing_parts(self.text.read(page))
        return [
            RuleFinding(kind=FindingKind.PAGE_PART_MISSING, rule_id=entry.id, subject=part, file=relative)
            for part in parts
        ]

    def _definition_findings(
        self, entry: RuleEntry, settings: RulesConfig
    ) -> Tuple[List[RuleFinding], List[RuleFinding], Optional[RuleDefinition]]:
        """Read the rule file of one rule.

        Args:
            entry (RuleEntry): The rule.
            settings (RulesConfig): The settings of the rules.

        Returns:
            Tuple[List[RuleFinding], List[RuleFinding], Optional[RuleDefinition]]: The findings, the questions and
                the definition, which is ``None`` when the file is missing or invalid.
        """
        relative = f"{settings.pages_dir}/{entry.id}{self.pages.DEFINITION_SUFFIX}"
        path = self.pages.definition_path(self.project_path(settings.pages_dir), entry.id)
        try:
            definition = self.pages.read_definition(path)
        except SERuleDefinitionUnreadableError:
            self.logger.warning("The rule file of %s is invalid.", entry.id)
            return (
                [RuleFinding(kind=FindingKind.RULE_FILE_INVALID, rule_id=entry.id, subject=relative, file=relative)],
                [],
                None,
            )
        if definition is None:
            self.logger.debug("The rule %s has no rule file.", entry.id)
            question = RuleFinding(
                kind=FindingKind.EXAMPLES_MISSING,
                rule_id=entry.id,
                subject="no examples, add them?",
                file=relative,
            )
            return [], [question], None
        paths = [definition.examples.broken, definition.examples.clean]
        paths.extend(item.path for item in definition.enforcers if item.path is not None)
        findings = [
            RuleFinding(kind=FindingKind.PATH_NOT_FOUND, rule_id=entry.id, subject=item, file=relative)
            for item in paths
            if item and not self.project_path(item).exists()
        ]
        return findings, [], definition

    def _enforcer_findings(
        self,
        entry: RuleEntry,
        settings: RulesConfig,
        registry: EnforcementRegistry,
        extra: List[Enforcer],
        invalid: bool = False,
    ) -> List[RuleFinding]:
        """Find the gaps of the enforcers of one rule.

        Args:
            entry (RuleEntry): The rule.
            settings (RulesConfig): The settings of the rules.
            registry (EnforcementRegistry): The enforcers of every rule.
            extra (List[Enforcer]): The enforcers of the rule file, which count with the registry's.
            invalid (bool): Whether the rule file is invalid, so that its enforcers are unknown.

        Returns:
            List[RuleFinding]: The findings, ``UNENFORCED`` alone when there is no enforcer.
        """
        enforcers = [*registry.enforcers(entry.id), *extra]
        if not enforcers and not invalid:
            self.logger.warning("The rule %s has no enforcer.", entry.id)
            return [RuleFinding(kind=FindingKind.UNENFORCED, rule_id=entry.id)]
        findings = [
            RuleFinding(
                kind=FindingKind.PATH_NOT_FOUND, rule_id=entry.id, subject=item.path, file=settings.registry_path
            )
            for item in registry.enforcers(entry.id)
            if item.path is not None and not self.project_path(item.path).exists()
        ]
        if enforcers and all(item.kind.is_reading for item in enforcers):
            self.logger.warning("The rule %s is enforced by an agent's reading only.", entry.id)
            findings.append(RuleFinding(kind=FindingKind.READING_ONLY, rule_id=entry.id))
        return findings

    def _entry_findings(
        self,
        entry: RuleEntry,
        settings: RulesConfig,
        listed: Set[str],
        registry: EnforcementRegistry,
        questions: List[RuleFinding],
        definitions: List[RuleDefinition],
    ) -> List[RuleFinding]:
        """Find every gap of one rule, none when it is retired.

        Args:
            entry (RuleEntry): The rule.
            settings (RulesConfig): The settings of the rules.
            listed (Set[str]): The IDs of the pages that exist.
            registry (EnforcementRegistry): The enforcers of every rule.
            questions (List[RuleFinding]): The questions, to which the rule's are added.
            definitions (List[RuleDefinition]): The definitions, to which the rule's is added.

        Returns:
            List[RuleFinding]: The findings of the rule, in order.
        """
        if entry.retired:
            self.logger.debug("The rule %s is retired.", entry.id)
            return []
        findings = self._page_findings(entry, settings, listed)
        if entry.statement_lines > settings.statement_lines_max:
            findings.append(
                RuleFinding(
                    kind=FindingKind.STATEMENT_TOO_LONG,
                    rule_id=entry.id,
                    subject=f"statement is {entry.statement_lines} lines, the limit is {settings.statement_lines_max}",
                    file=settings.index_path,
                    line=entry.line,
                )
            )
        gaps, asked, definition = self._definition_findings(entry, settings)
        questions.extend(asked)
        if definition is not None:
            definitions.append(definition)
        extra = definition.enforcers if definition is not None else []
        invalid = any(gap.kind is FindingKind.RULE_FILE_INVALID for gap in gaps)
        findings.extend(self._enforcer_findings(entry, settings, registry, extra, invalid))
        findings.extend(gaps)
        return findings

    def _enforcer_names(self, report: RuleReport, entry: RuleEntry) -> str:
        """Write the enforcer kinds of one rule.

        Args:
            report (RuleReport): The report.
            entry (RuleEntry): The rule.

        Returns:
            str: The kinds joined by ``, ``, one in both the registry and the rule file named once, a kind
                whose path is not found followed by it, or ``none``.
        """
        missing = {
            finding.subject for finding in report.findings_of(entry.id) if finding.kind == FindingKind.PATH_NOT_FOUND
        }
        definition = report.definition_of(entry.id)
        enforcers = list(report.registry.enforcers(entry.id))
        enforcers.extend(item for item in (definition.enforcers if definition else []) if item not in enforcers)
        names = [f"{item.kind.value} {item.path}" if item.path in missing else item.kind.value for item in enforcers]
        self.logger.debug("The rule %s has %d enforcers.", entry.id, len(names))
        return ", ".join(names) if names else "none"

    def _verdict(self, report: RuleReport, entry: RuleEntry) -> str:
        """Write the verdict of one rule.

        Args:
            report (RuleReport): The report.
            entry (RuleEntry): The rule.

        Returns:
            str: ``retired``, ``FAIL`` and the words of its findings, ``ASK`` or ``ok``.
        """
        if entry.retired:
            return "retired"
        words: List[str] = []
        for finding in report.findings_of(entry.id):
            if finding.kind in self.INDEX_KINDS:
                continue
            if finding.kind in self.PACK_KINDS and finding.kind.words in words:
                continue
            words.append(finding.kind.words)
        self.logger.debug("The rule %s has %d failing findings.", entry.id, len(words))
        if words:
            return f"FAIL {', '.join(words)}"
        if report.questions_of(entry.id):
            return self.ASK
        return "ok"

    def _failed_line(self, report: RuleReport, index_count: int) -> str:
        """Write the last line of a report that failed.

        Args:
            report (RuleReport): The report.
            index_count (int): The findings listed under the index.

        Returns:
            str: ``FAILED``, or ``FAILED_BUDGET`` when the budget was measured.
        """
        rules = len(report.findings) - index_count
        if report.budget is None:
            return self.FAILED.format(rules=rules, index=index_count)
        self.logger.debug("The budget has %d findings.", len(report.budget.findings))
        return self.FAILED_BUDGET.format(rules=rules, index=index_count, budget=len(report.budget.findings))

    def _index_line(self, kind: FindingKind, rule_id: Optional[str], subject: Optional[str]) -> str:
        """Write the line of one finding under the index.

        Args:
            kind (FindingKind): The kind of the finding.
            rule_id (Optional[str]): The rule concerned.
            subject (Optional[str]): What the finding names.

        Returns:
            str: The line.
        """
        match kind:
            case FindingKind.STATEMENT_TOO_LONG:
                return f"Index  {rule_id}: {subject}  FAIL"
            case FindingKind.PAGE_UNLISTED:
                return f"Index  {rule_id}: page {subject} is not in the index  FAIL"
            case _:
                return f"Index  {rule_id}: registry entry for a rule not in the index  FAIL"

    def _backlog_lines(self, report: RuleReport) -> List[str]:
        """Write the lines of the backlogs and of the packs.

        Args:
            report (RuleReport): The report.

        Returns:
            List[str]: The backlogs left on a warning, then the open backlogs, the breaks, the rules turned off that
                came back and the packs that are not valid.
        """
        lines: List[str] = []
        for backlog in report.backlogs:
            definition = report.definition_of(backlog.rule)
            if not backlog.files or definition is None or definition.severity is not RuleSeverity.WARNING:
                continue
            if len(backlog.files) == 1:
                lines.append(self.BACKLOG_LEFT_ONE.format(rule=backlog.rule))
            else:
                lines.append(self.BACKLOG_LEFT.format(rule=backlog.rule, count=len(backlog.files)))
        lines.extend(
            f"Backlog  {finding.rule_id}: {finding.subject}  FAIL"
            for finding in report.findings
            if finding.kind is FindingKind.BACKLOG_OPEN
        )
        for kind, label in (
            (FindingKind.RULE_BROKEN, "Break"),
            (FindingKind.RULE_OFF_PRESENT, "Off"),
        ):
            lines.extend(
                f"{label}  {finding.rule_id}: {finding.subject}  FAIL"
                for finding in report.findings
                if finding.kind is kind
            )
        lines.extend(
            f"Pack  {finding.subject}  FAIL" for finding in report.findings if finding.kind is FindingKind.PACK_INVALID
        )
        self.logger.debug("Wrote %d backlog and pack lines.", len(lines))
        return lines

    ############################
    # Publicly Exposed Methods #
    ############################

    def inspect(self, settings: RulesConfig, only: Optional[str] = None) -> RuleReport:
        """Check the rules of the project.

        Args:
            settings (RulesConfig): The settings of the rules.
            only (Optional[str]): The one rule to keep, every rule when ``None``.

        Returns:
            RuleReport: The entries read, the gaps found, the questions asked and the rule files read.

        Raises:
            SERuleIndexMalformedError: If the index is malformed.
            SERuleRegistryUnreadableError: If the registry is unreadable.
            SERuleUnknownError: If ``only`` names no rule of the index.
        """
        entries = self.index.entries(self.project_path(settings.index_path))
        page_ids = self.pages.ids(self.project_path(settings.pages_dir))
        registry = self.registry.load(self.project_path(settings.registry_path))
        listed = set(page_ids)
        known = {entry.id for entry in entries}
        findings: List[RuleFinding] = []
        questions: List[RuleFinding] = []
        definitions: List[RuleDefinition] = []
        for entry in entries:
            findings.extend(self._entry_findings(entry, settings, listed, registry, questions, definitions))
        for page_id in page_ids:
            if page_id not in known:
                findings.append(
                    RuleFinding(
                        kind=FindingKind.PAGE_UNLISTED,
                        rule_id=page_id,
                        subject=f"{settings.pages_dir}/{page_id}{self.pages.SUFFIX}",
                    )
                )
        for rule_id in registry.rule_ids:
            if rule_id not in known:
                findings.append(
                    RuleFinding(
                        kind=FindingKind.ENTRY_UNKNOWN, rule_id=rule_id, subject=rule_id, file=settings.registry_path
                    )
                )
        if only is not None:
            if only not in known:
                self.logger.error("The rule %s is not in the index.", only)
                raise SERuleUnknownError(f"The rule {only} is not in the index.", "Choose a rule of the index.")
            entries = [entry for entry in entries if entry.id == only]
            findings = [finding for finding in findings if finding.rule_id == only]
            questions = [question for question in questions if question.rule_id == only]
            definitions = [definition for definition in definitions if definition.id == only]
        self.logger.info("Checked %d rules and found %d gaps.", len(entries), len(findings))
        return RuleReport(
            entries=entries,
            page_count=len(page_ids),
            registry_path=settings.registry_path,
            registry=registry,
            statement_lines_max=settings.statement_lines_max,
            findings=findings,
            questions=questions,
            definitions=definitions,
        )

    def show(self, report: RuleReport, project: str) -> None:
        """Print the report.

        Args:
            report (RuleReport): The report to print.
            project (str): The name of the project.

        Notes:
            - Everything goes through the console, in the order of S-F7-01.
        """
        self.console.header(self.COMMAND, f"project: {project}")
        self.console.text(
            f"Rules  {len(report.entries)} in the index, {report.page_count} pages, registry {report.registry_path}"
        )
        rows: List[Tuple[str, str, str]] = [
            (entry.id, self._enforcer_names(report, entry), self._verdict(report, entry)) for entry in report.entries
        ]
        if rows:
            table = [self.HEADERS, *rows]
            first = max(len(row[0]) for row in table)
            second = max(len(row[1]) for row in table)
            for row in table:
                self.console.text(f"{row[0].ljust(first)}  {row[1].ljust(second)}  {row[2]}".rstrip())
        indexed = [finding for finding in report.findings if finding.kind in self.INDEX_KINDS]
        for finding in indexed:
            self.console.text(self._index_line(finding.kind, finding.rule_id, finding.subject))
        for finding in report.findings:
            if finding.kind in self.PROOF_KINDS:
                self.console.text(f"Proof  {finding.rule_id}: {finding.kind.words}: {finding.subject}  FAIL")
        for line in self._backlog_lines(report):
            self.console.text(line)
        for finding in report.findings:
            if finding.kind in self.LESSON_KINDS:
                self.console.text(
                    self.LESSON_LINE.format(file=finding.file, kind=finding.kind.words, subject=finding.subject)
                )
        count = len(report.questions)
        ending = "" if not count else self.QUESTION if count == 1 else self.QUESTIONS.format(count=count)
        measured = report.budget
        if measured is not None:
            self.budget.show(measured)
        if not report.entries:
            self.console.text(self.EMPTY)
            if not report.passed:
                self.console.text(self._failed_line(report, len(indexed)))
        elif report.passed:
            done = self.DONE if measured is None else self.DONE_BUDGET
            self.console.text(done.format(count=len(report.entries)) + ending)
        else:
            self.console.text(self._failed_line(report, len(indexed)) + ending)
        self.logger.info("Printed the report of %d rules.", len(report.entries))

    async def check(self, only: Optional[str] = None) -> ExitCode:
        """Check the rules, prove them on their examples and print the report.

        Args:
            only (Optional[str]): The one rule to check, every rule when ``None``.

        Returns:
            ExitCode: ``SUCCESS`` when the report passed, else ``FAILURE``.
        """
        config = self.harness()
        settings = self.settings(config)
        report = self.inspect(settings, only)
        report = await self.enforcer.prove(self.root, settings, report)
        report = await self.backlogs.review(config, report)
        if only is None:
            found = self.packs.findings(config, report)
            found.extend(self.lessons.findings(settings))
            report = report.model_copy(update={"findings": [*report.findings, *found]})
        if only is None:
            report = report.model_copy(update={"budget": self.budget.measure(config, settings)})
        self.show(report, config.project.name)
        if report.passed:
            self.logger.info("Every rule is enforced.")
            return ExitCode.SUCCESS
        budget_count = len(report.budget.findings) if report.budget is not None else 0
        self.logger.warning("The check found %d gaps.", len(report.findings) + budget_count)
        return ExitCode.FAILURE

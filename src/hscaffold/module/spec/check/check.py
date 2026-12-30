from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import PurePosixPath
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind, ThemeRole
from hscaffold.core.terminal.progress.enums import StepState
from hscaffold.core.terminal.progress.progress import ProgressTracker
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.check.enums import SpecCheckName, SpecReportFormat
from hscaffold.model.module.spec.check.finding.finding import SpecFinding
from hscaffold.model.module.spec.clarification.enums import ClarificationAnswer, ClarificationCheck
from hscaffold.model.module.spec.clarification.question.question import ClarificationQuestion
from hscaffold.module.board.release.definition.page.page import ReleasePageFile
from hscaffold.module.spec.check.semantic.semantic import SemanticCheck
from hscaffold.module.spec.check.structure.page.flowchart import SpecFlowchartCheck
from hscaffold.module.spec.check.structure.page.navigation import SpecNavigationCheck
from hscaffold.module.spec.check.structure.page.section import SpecSectionCheck
from hscaffold.module.spec.check.structure.reference.id import SpecIdCheck
from hscaffold.module.spec.check.structure.reference.link import SpecLinkCheck
from hscaffold.module.spec.check.structure.release.release import SpecReleaseCheck
from hscaffold.module.spec.clarification.clarification import SpecClarification
from hscaffold.module.spec.contradiction.contradiction import ContradictionCheck
from hscaffold.module.spec.duplicate.duplicate import DuplicateCheck
from hscaffold.module.spec.exception import SESpecFolderMissing, SESpecPageUnreadable
from hscaffold.module.spec.flow import SpecFlow
from hscaffold.module.spec.page.template.template import SpecPageTemplate
from hscaffold.module.spec.screen.screen import SpecScreenTemplate
from hscaffold.module.spec.tree.tree import SpecTree
from hscaffold.module.spec.usage.usage import UsageCheck
from hscaffold.module.ticket.opening.roadmap.roadmap import Roadmap


class SpecCheck(SpecFlow):
    """Check the specifications folder and print the report, the flow behind ``hscaffold spec check``.

    Attributes:
        COMMAND (ClassVar[str]): The name of the command.
        FOLDER_KEY (ClassVar[str]): The key of the configuration that names the folder.
        MISSING_ACTION (ClassVar[str]): What to do when the folder does not exist.
        ORDER (ClassVar[Tuple[SpecCheckName, ...]]): The checks, in the order of the count line.
        WIDTH_COLS_MIN (ClassVar[int]): The width under which a plain finding goes below its page.
        REFUSING (ClassVar[Tuple[ClarificationCheck, ...]]): The checks whose unanswered finding is a failure.
        REFUSAL (ClassVar[str]): The template of the failure line of an unanswered finding.
        report_format (SpecReportFormat): The format of the report.
        checks (List[SemanticCheck]): The semantic checks, run after the structural ones.
        screen (SpecScreenTemplate): The GUI screen templates, judged when an interface is declared.
        logger (Logger): Logger instance.

    Notes:
        - The structural checks write no file: an approved edit and the record are written by ``SpecClarification``.
        - The report sorts nothing: it prints the findings in the order it is given them.
        - An empty list runs no semantic check.
        - The contradiction, usage and duplicate checks run by default.
        - A usage or duplicate question with no option picked fails the check (D58): skipped, answered freely,
          or not asked for lack of a terminal and of a recorded answer.
        - The exit code comes from the structural findings and those refused questions.
          The questions of the other checks never change it (BR-F4-08).
        - In the JSON format the report is one object, and no question is asked.
    """

    COMMAND: ClassVar[str] = "spec check"
    FOLDER_KEY: ClassVar[str] = "specs.folder"
    MISSING_ACTION: ClassVar[str] = "Run hscaffold spec init, or name another folder with --folder."
    ORDER: ClassVar[Tuple[SpecCheckName, ...]] = (
        SpecCheckName.SECTIONS,
        SpecCheckName.IDS,
        SpecCheckName.LINKS,
        SpecCheckName.NAVIGATION,
        SpecCheckName.FLOWCHARTS,
        SpecCheckName.RELEASES,
    )
    WIDTH_COLS_MIN: ClassVar[int] = 80
    REFUSING: ClassVar[Tuple[ClarificationCheck, ...]] = (ClarificationCheck.DUPLICATE, ClarificationCheck.USAGE)
    REFUSAL: ClassVar[str] = (
        "FAIL  {page}  line {line}  {check}  {finding} "
        "Not answered: run hscaffold spec check in a terminal to answer it."
    )

    def __init__(
        self,
        roots: ScopeRoots,
        folder: Optional[str] = None,
        console: Optional[TerminalConsole] = None,
        report_format: SpecReportFormat = SpecReportFormat.TEXT,
        checks: Optional[Sequence[SemanticCheck]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The root folder of each scope, the project one is used.
            folder (Optional[str]): The specifications folder, ``DEFAULT_FOLDER`` when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            report_format (SpecReportFormat): The format of the report.
            checks (Optional[Sequence[SemanticCheck]]): The semantic checks, the three of ``spec check`` when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, folder, console)
        self.report_format = report_format
        self.checks: List[SemanticCheck] = (
            [ContradictionCheck(), UsageCheck(), DuplicateCheck()] if checks is None else list(checks)
        )
        self.screen = SpecScreenTemplate()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _alternatives(
        self, tree: SpecTree, config: HarnessConfig, templates: Dict[str, List[str]]
    ) -> Dict[str, List[List[str]]]:
        """Read the other headings a screen page may follow when an interface is declared.

        Args:
            tree (SpecTree): The tree, whose kinds are listed.
            config (HarnessConfig): The validated ``harness.yaml``.
            templates (Dict[str, List[str]]): The headings of each kind code, changed in place for the screen kind.

        Returns:
            Dict[str, List[List[str]]]: The gui-list then the terminal headings of the screen kind, else none.
        """
        code = self.screen.KIND_CODE
        kind = next((item for item in tree.kinds if item.code == code), None)
        if kind is None or not self.screen.is_declared(config):
            return {}
        terminal = templates.get(code)
        sections = [
            self.screen.sections(self.screen.text(self.root, self.folder, item, config))
            for item in self.screen.kinds(kind)
        ]
        templates[code] = sections[0]
        self.logger.debug("The screen kind takes the GUI templates.")
        return {code: [sections[1]] + ([terminal] if terminal else [])}

    def _templates(self, tree: SpecTree, config: HarnessConfig) -> Dict[str, List[str]]:
        """Read the sections of the template of each kind.

        Args:
            tree (SpecTree): The tree, whose kinds are listed.
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            Dict[str, List[str]]: The headings of each kind code whose template is shipped.
        """
        template = SpecPageTemplate()
        shipped = {entry.id for entry in template.entries()}
        templates: Dict[str, List[str]] = {}
        for kind in tree.kinds:
            if kind.template in shipped:
                templates[kind.code] = template.sections(template.text(self.root, self.folder, kind, config))
        self.logger.debug("Read the sections of %d kinds.", len(templates))
        return templates

    def _from_folder(self, path: str) -> Optional[str]:
        """Give a path of the project from the specifications folder.

        Args:
            path (str): The path from the root.

        Returns:
            Optional[str]: The path from the folder, ``None`` when it is not inside it.
        """
        target = PurePosixPath(path)
        if not target.is_relative_to(self.folder):
            self.logger.debug("%s is not inside %s.", path, self.folder)
            return None
        self.logger.debug("%s is inside %s.", path, self.folder)
        return target.relative_to(self.folder).as_posix()

    def _finding_line(self, finding: SpecFinding) -> str:
        """Build the line of one finding.

        Args:
            finding (SpecFinding): The finding.

        Returns:
            str: The line, with its columns kept.
        """
        return f"  line {finding.line:<5}{finding.check.value:<12}{finding.message}"

    def _write_plain(self, findings: Sequence[SpecFinding]) -> None:
        """Write one ``FAIL`` line per finding, the page apart on a narrow terminal.

        Args:
            findings (Sequence[SpecFinding]): The findings.
        """
        width = self.console.probe.width()
        narrow = width is not None and width < self.WIDTH_COLS_MIN
        self.logger.debug("Writing %d plain findings, narrow: %s.", len(findings), narrow)
        for finding in findings:
            if narrow:
                self.console.write(f"FAIL  {finding.page}")
                self.console.write(self._finding_line(finding))
            else:
                self.console.write(
                    f"FAIL  {finding.page}  line {finding.line}  {finding.check.value}  {finding.message}"
                )

    def _write_rich(self, page_count: int, kind_count: int, findings: Sequence[SpecFinding]) -> None:
        """Write the header, the findings by page, the counts and the result.

        Args:
            page_count (int): The number of pages checked.
            kind_count (int): The number of page kinds.
            findings (Sequence[SpecFinding]): The findings.
        """
        self.logger.debug("Writing the rich report of %s.", self.folder)
        theme = self.console.theme
        icon = theme.command_icon("spec")
        self.console.text(f"{icon} Checking {self.folder}  {page_count} pages, {kind_count} kinds", ThemeRole.ACCENT)
        failed = theme.icon(LineKind.FAILED)
        previous: Optional[str] = None
        pages: List[str] = []
        for finding in findings:
            if finding.page != previous:
                self.console.text(f"{failed} FAIL  {finding.page}", ThemeRole.ERROR)
                previous = finding.page
                if finding.page not in pages:
                    pages.append(finding.page)
            self.console.write(self._finding_line(finding))
        if not findings:
            done = theme.icon(LineKind.DONE)
            self.console.text(f"{done} Result   ok: {page_count} pages, no breach. Exit code 0.", ThemeRole.SUCCESS)
            return
        counts = "   ".join(
            f"{name.value} {sum(1 for finding in findings if finding.check == name)}" for name in self.ORDER
        )
        self.console.write(f"Checks   {counts}")
        breaches = len(findings)
        noun = "breach" if breaches == 1 else "breaches"
        page_noun = "page" if len(pages) == 1 else "pages"
        self.console.text(
            f"{failed} Result   FAIL: {breaches} {noun} in {len(pages)} {page_noun}. Exit code 1.",
            ThemeRole.ERROR,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self) -> SpecTree:
        """Read every page of the folder, with a progress line on a rich terminal in the text format only.

        Returns:
            SpecTree: The tree with every page added.

        Raises:
            SESpecFolderInvalid: When the folder is not a folder below the project root.
            SESpecFolderMissing: When the folder does not exist.
            SESpecPageUnreadable: When a page cannot be read as UTF-8 text.
        """
        self.folder = self._normalised_folder(self.folder)
        base = self.root / self.folder
        if not base.is_dir():
            self.logger.error("The specifications folder %s does not exist.", self.folder)
            raise SESpecFolderMissing(
                f"Cannot check: {self.folder} does not exist, the folder of {self.FOLDER_KEY}.",
                self.MISSING_ACTION,
            )
        tree = SpecTree(base)
        paths = tree.paths()
        tracker: Optional[ProgressTracker] = None
        if self.report_format == SpecReportFormat.TEXT and not self.console.probe.is_plain():
            tracker = ProgressTracker(self.console, 1)
            tracker.begin_step(f"Checking {self.folder}", len(paths), "pages")
        try:
            for path in paths:
                tree.add(path)
                if tracker:
                    tracker.advance()
        except SESpecPageUnreadable:
            self.logger.error("A page of %s cannot be read.", self.folder)
            if tracker:
                tracker.end_step(StepState.FAILED)
            raise
        if tracker:
            tracker.end_step()
        self.logger.info("Read %d pages of %s.", len(paths), self.folder)
        return tree

    def findings(self, tree: SpecTree, config: HarnessConfig) -> List[SpecFinding]:
        """Run the six checks.

        Args:
            tree (SpecTree): The tree read.
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            List[SpecFinding]: The findings, sorted by page, line, check in report order and message.
        """
        found: List[SpecFinding] = []
        templates = self._templates(tree, config)
        alternatives = self._alternatives(tree, config, templates)
        found.extend(SpecSectionCheck(templates, alternatives).check(tree))
        releases_page = self._from_folder(ReleasePageFile(self.root, config).relative())
        phases_folder = self._from_folder(Roadmap.PHASES_FOLDER)
        found.extend(SpecIdCheck(releases_page, phases_folder).check(tree))
        found.extend(SpecLinkCheck().check(tree))
        found.extend(SpecNavigationCheck().check(tree))
        found.extend(SpecFlowchartCheck().check(tree))
        found.extend(SpecReleaseCheck(self.root, config, self.folder).check(tree))
        found.sort(key=lambda item: (item.page, item.line, self.ORDER.index(item.check), item.message))
        self.logger.debug("The checks found %d breaches.", len(found))
        return found

    def write_report(self, page_count: int, kind_count: int, findings: Sequence[SpecFinding]) -> None:
        """Write the report of one check.

        Args:
            page_count (int): The number of pages checked.
            kind_count (int): The number of page kinds.
            findings (Sequence[SpecFinding]): The findings, sorted, printed in that order.

        Notes:
            - Plain mode writes nothing when there is no finding.
        """
        self.logger.info("Checked %d pages in %d kinds, found %d breaches.", page_count, kind_count, len(findings))
        if self.console.probe.is_plain():
            self._write_plain(findings)
            return
        self._write_rich(page_count, kind_count, findings)

    def write_json(self, findings: Sequence[SpecFinding], questions: Sequence[ClarificationQuestion]) -> None:
        """Write the findings and the questions as one JSON object.

        Args:
            findings (Sequence[SpecFinding]): The structural findings.
            questions (Sequence[ClarificationQuestion]): The questions the semantic checks raised.
        """
        report = {
            "findings": [
                {"check": item.check.value, "line": item.line, "message": item.message, "page": item.page}
                for item in findings
            ],
            "questions": [question.model_dump(mode="json", by_alias=True) for question in questions],
        }
        self.logger.info("Writing %d findings and %d questions as JSON.", len(findings), len(questions))
        self.console.write(json.dumps(report, sort_keys=True, indent=2, ensure_ascii=True))

    def refusals(self, questions: Sequence[ClarificationQuestion]) -> List[ClarificationQuestion]:
        """List the questions that refuse the check, those of a refusing check with no option picked (D58).

        Args:
            questions (Sequence[ClarificationQuestion]): The questions in their last state.

        Returns:
            List[ClarificationQuestion]: The refused questions, in the given order.

        Notes:
            - No answer, ``skip`` and the free option pick no option. ``keep`` and any other option do.
        """
        refused: List[ClarificationQuestion] = []
        for question in questions:
            if question.check not in self.REFUSING:
                continue
            match question.answer:
                case None | ClarificationAnswer.SKIP:
                    refused.append(question)
                case ClarificationAnswer.KEEP:
                    continue
                case number if question.options[number - 1].free:
                    refused.append(question)
        self.logger.debug("%d of %d questions are refused.", len(refused), len(questions))
        return refused

    def write_refusals(self, refused: Sequence[ClarificationQuestion]) -> None:
        """Write one failure line per unanswered finding, then the result line.

        Args:
            refused (Sequence[ClarificationQuestion]): The refused questions, nothing is written for none.
        """
        if not refused:
            self.logger.debug("No finding is left unanswered.")
            return
        lines = [
            self.REFUSAL.format(
                page=question.page, line=question.line, check=question.check.value, finding=question.finding
            )
            for question in refused
        ]
        lines.append(f"Result   FAIL: {len(refused)} unanswered findings. Exit code 1.")
        plain = self.console.probe.is_plain()
        for line in lines:
            if plain:
                self.console.write(line)
            else:
                self.console.text(line, ThemeRole.ERROR)
        self.logger.info("Refused %d unanswered findings.", len(refused))

    def check(self) -> ExitCode:
        """Check the folder, raise the questions and print the report.

        Returns:
            ExitCode: ``FAILURE`` with a structural finding or a refused question, else ``SUCCESS``.

        Raises:
            SELifecycleConfigRefused: When ``harness.yaml`` cannot be used.
            SESpecModuleOff: When ``modules.specs`` is false.
            SESpecFolderInvalid: When the folder is not a folder below the project root.
            SESpecFolderMissing: When the folder does not exist.
            SESpecPageUnreadable: When a page cannot be read as UTF-8 text.

        Notes:
            - The summary of the questions gives the exit code returned. The refusals are written after it.
            - A question closed by an earlier run is not raised, so it never refuses.
        """
        config = self._spec_config()
        tree = self.read()
        found = self.findings(tree, config)
        code = ExitCode.FAILURE if found else ExitCode.SUCCESS
        as_text = self.report_format == SpecReportFormat.TEXT
        clarification = SpecClarification(self.root, tree, self.console)
        questions = clarification.raise_all(self.checks, config, asking=as_text)
        if as_text:
            kinds = {kind.code for kind in map(tree.kind_of, tree.pages()) if kind is not None}
            self.write_report(len(tree.pages()), len(kinds), found)
            questions = clarification.settle(questions, len(found), code, self.refusals)
            refused = self.refusals(questions)
            self.write_refusals(refused)
        else:
            self.write_json(found, questions)
            refused = self.refusals(questions)
        self.logger.info("Checked %s, found %d breaches, refused %d.", self.folder, len(found), len(refused))
        return ExitCode.FAILURE if refused else code

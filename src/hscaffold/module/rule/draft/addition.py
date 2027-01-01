from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.draft.draft import RuleDraft
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.enums import FindingKind, RuleSeverity
from hscaffold.model.module.rule.example.example import RuleExamples
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.model.module.rule.page.page import RulePage
from hscaffold.model.module.rule.registry.enforcement.enforcement import RuleEnforcement
from hscaffold.model.module.rule.registry.registry import EnforcementRegistry
from hscaffold.model.module.rule.report.report import RuleReport
from hscaffold.module.rule.check.check import RuleCheck
from hscaffold.module.rule.draft.backlog.backlog import RuleBacklog
from hscaffold.module.rule.draft.exception import SERuleDraftAgentConfirmationError
from hscaffold.module.rule.draft.file import RuleDraftFile
from hscaffold.module.rule.draft.stage.stage import RuleDraftStage
from hscaffold.module.rule.draft.write.write import RuleDraftWrite
from hscaffold.module.rule.enforcer.enforcer import RuleEnforcer
from hscaffold.module.rule.enforcer.registry.file import EnforcementRegistryFile
from hscaffold.module.rule.exception import SERuleEnforcerPathMissingError, SERulePageExistsError
from hscaffold.module.rule.flow import RulesFlow
from hscaffold.module.rule.index.index import RuleIndexFile
from hscaffold.module.rule.index.page.page import RulePageFile


class RuleAddition(RulesFlow):
    """The flow behind ``hscaffold rule add``: prove the rule on its examples, preview it, ask, then save it.

    Attributes:
        COMMAND (ClassVar[str]): The name of the command, in the header of the preview.
        AGENT_VARIABLE (ClassVar[str]): The variable that is set, and not empty, in a process started for an agent.
        EXAMPLES_FOLDER (ClassVar[str]): The folder of the examples, below the folder of the pages.
        WRITE_QUESTION (ClassVar[str]): The question that asks to save the rule.
        NOT_PROVED (ClassVar[str]): The sentence printed when the rule does not prove itself.
        DECLINED (ClassVar[str]): The sentence printed when the person declines.
        UNATTENDED (ClassVar[str]): The sentence printed when nothing is saved for lack of a terminal.
        NEXT_STEP (ClassVar[str]): The command that gives the new rule to the tools.
        text (TextFile): The reader and writer of the files.
        pages (RulePageFile): The renderer of the pages and of the rule files.
        index (RuleIndexFile): The reader of the index and the renderer of its entries.
        registry (EnforcementRegistryFile): The reader and renderer of the enforcement registry.
        drafts (RuleDraftFile): The reader of the draft.
        enforcer (RuleEnforcer): The proof of the enforcers on the examples.
        backlog (RuleBacklog): The finder of the files that already break the rule.
        check (RuleCheck): The check of the saved rule.
        logger (Logger): The logger of the flow.

    Notes:
        - **Nothing is written before the person has approved the preview**, and an agent never confirms for them
          (REQ-T08-07).
        - **No rule text is logged**, only IDs, paths and counts.
        - The proof runs in a temporary folder, so the project is untouched until the save.
        - A rule that cannot be saved whole leaves every file as it was.
    """

    COMMAND: ClassVar[str] = "rule add"
    AGENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_AGENT"
    EXAMPLES_FOLDER: ClassVar[str] = "examples"
    WRITE_QUESTION: ClassVar[str] = "Save the rule?"
    NOT_PROVED: ClassVar[str] = "Nothing saved: the rule does not prove itself on its examples."
    DECLINED: ClassVar[str] = "Nothing written."
    UNATTENDED: ClassVar[str] = (
        "Nothing written: no terminal to confirm. Run hscaffold rule add {draft} --yes to save the rule."
    )
    NEXT_STEP: ClassVar[str] = "hscaffold upgrade"

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        text: Optional[TextFile] = None,
        enforcer: Optional[RuleEnforcer] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            text (Optional[TextFile]): The file reader and writer, a new one when ``None``.
            enforcer (Optional[RuleEnforcer]): The proof to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.text = text if text else TextFile()
        self.pages = RulePageFile(self.text)
        self.index = RuleIndexFile(root, self.console, self.pages, self.text)
        self.registry = EnforcementRegistryFile(self.text)
        self.drafts = RuleDraftFile(self.text)
        self.enforcer = enforcer if enforcer else RuleEnforcer()
        self.backlog = RuleBacklog(root, self.enforcer)
        self.check = RuleCheck(root, self.console, self.index, self.pages, self.registry, self.text, self.enforcer)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _by_agent(self) -> bool:
        """Tell whether the process was started for an agent.

        Returns:
            bool: ``True`` when ``AGENT_VARIABLE`` is set and not empty.
        """
        return bool(self.console.probe.environment.get(self.AGENT_VARIABLE))

    def _require_paths(self, draft: RuleDraft) -> None:
        """Check that every path an enforcer names is in the project.

        Args:
            draft (RuleDraft): The draft.

        Raises:
            SERuleEnforcerPathMissingError: When an enforcer names a path that is not in the project.
        """
        for enforcer in draft.enforcers:
            if enforcer.path is not None and not self.project_path(enforcer.path).exists():
                self.logger.error("The enforcer path %s is not in the project.", enforcer.path)
                raise SERuleEnforcerPathMissingError(
                    f"The enforcer names {enforcer.path}, which is not in the project.",
                    "Write the file first, or fix the path of the enforcer.",
                )
        self.logger.debug("Checked the paths of %d enforcers.", len(draft.enforcers))

    def _locations(self, settings: RulesConfig, rule_id: str, draft: RuleDraft) -> Tuple[str, str]:
        """Give the project-relative paths of the two examples.

        Args:
            settings (RulesConfig): The settings of the rules.
            rule_id (str): The ID of the new rule.
            draft (RuleDraft): The draft.

        Returns:
            Tuple[str, str]: The paths of the broken and of the clean example.
        """
        base = f"{settings.pages_dir}/{self.EXAMPLES_FOLDER}/{rule_id}"
        self.logger.debug("The examples of %s go below %s.", rule_id, base)
        return f"{base}/broken/{draft.broken.name}", f"{base}/clean/{draft.clean.name}"

    def _require_free(self, settings: RulesConfig, rule_id: str) -> None:
        """Check that nothing of the new rule exists yet.

        Args:
            settings (RulesConfig): The settings of the rules.
            rule_id (str): The ID of the new rule.

        Raises:
            SERulePageExistsError: When the page, the rule file or the examples folder of the ID exists.
        """
        folder = self.project_path(settings.pages_dir)
        taken = [
            self.pages.page_path(folder, rule_id),
            self.pages.definition_path(folder, rule_id),
            folder / self.EXAMPLES_FOLDER / rule_id,
        ]
        for path in taken:
            if path.exists():
                self.logger.error("%s already exists.", path)
                raise SERulePageExistsError(
                    f"{path} already exists.",
                    "Move or remove it, or choose another rule ID.",
                )
        self.logger.debug("Nothing exists yet for %s.", rule_id)

    def _show_findings(self, findings: List[RuleFinding], broken: str, clean: str) -> None:
        """Print what the proof found, the two examples and the refusal.

        Args:
            findings (List[RuleFinding]): The findings of the proof.
            broken (str): The project-relative path of the broken example.
            clean (str): The project-relative path of the clean example.
        """
        for finding in findings:
            words = finding.kind.words
            self.console.line(LineKind.FAILED, f"{words}: {finding.subject}" if finding.subject else words)
        self.console.line(LineKind.INFORMATION, f"Broken example: {broken}")
        self.console.line(LineKind.INFORMATION, f"Clean example: {clean}")
        self.console.line(LineKind.REFUSED, self.NOT_PROVED)
        self.logger.warning("The draft does not prove itself: %d findings.", len(findings))

    def _show_preview(
        self,
        rule_id: str,
        draft: RuleDraft,
        definition: RuleDefinition,
        files: Dict[Path, str],
        entry_text: str,
    ) -> None:
        """Print the preview of the rule, before anything is written.

        Args:
            rule_id (str): The ID of the new rule.
            draft (RuleDraft): The draft.
            definition (RuleDefinition): The rule file as it will be saved.
            files (Dict[Path, str]): The text of each file to write, by path.
            entry_text (str): The index entry to add.
        """
        broken = definition.examples.broken
        clean = definition.examples.clean
        self.console.header(self.COMMAND, f"{rule_id}: {draft.title}")
        self.console.line(LineKind.DONE, f"Broken example flagged: {broken}")
        self.console.line(LineKind.DONE, f"Clean example accepted: {clean}")
        if definition.severity != draft.severity:
            self.console.line(
                LineKind.WARNING,
                f"Severity: {definition.severity.value}, as the project already has files in the scope.",
            )
        else:
            self.console.line(LineKind.INFORMATION, f"Severity: {definition.severity.value}")
        for name in definition.backlog:
            self.console.line(LineKind.WARNING, f"Backlog: {name}")
        for path in files:
            verb = "Change" if path.exists() else "Create"
            self.console.line(LineKind.INFORMATION, f"{verb} {path.relative_to(self.root).as_posix()}")
        page_text, definition_text = list(files.values())[:2]
        self.console.text(page_text)
        self.console.text(definition_text)
        self.console.text(entry_text)
        self.logger.debug("Printed the preview of %s for %d files.", rule_id, len(files))

    def _approved(self, draft: Path, assume_yes: bool) -> bool:
        """Tell whether the person approves the save, asking when they have not said yes already.

        Args:
            draft (Path): The draft file, named in the unattended sentence.
            assume_yes (bool): Whether ``--yes`` was given.

        Returns:
            bool: ``True`` when the rule may be saved.
        """
        if assume_yes:
            self.logger.debug("The save is approved by --yes.")
            return True
        if self._by_agent():
            self.logger.warning("An agent started this process, so nothing is asked.")
            self.console.line(LineKind.WARNING, self.UNATTENDED.format(draft=draft))
            return False
        try:
            answer = ConfirmPrompt(self.console, self.WRITE_QUESTION, "--yes", default=False).ask()
        except SETerminalNonInteractiveError:
            self.logger.warning("The question ended with no usable answer, which is read as no.")
            answer = ConfirmAnswer.NO
        match answer:
            case ConfirmAnswer.YES:
                return True
            case ConfirmAnswer.UNATTENDED:
                self.console.line(LineKind.WARNING, self.UNATTENDED.format(draft=draft))
            case _:
                self.console.line(LineKind.INFORMATION, self.DECLINED)
        self.logger.info("Nothing was written.")
        return False

    def _definition(self, rule_id: str, draft: RuleDraft, broken: str, clean: str) -> RuleDefinition:
        """Build the rule file of a draft, with the severity of the draft and no backlog.

        Args:
            rule_id (str): The ID of the new rule.
            draft (RuleDraft): The draft.
            broken (str): The project-relative path of the broken example.
            clean (str): The project-relative path of the clean example.

        Returns:
            RuleDefinition: The rule file.
        """
        self.logger.debug("Built the rule file of %s.", rule_id)
        return RuleDefinition(
            id=rule_id,
            scope=draft.scope,
            severity=draft.severity,
            examples=RuleExamples(broken=broken, clean=clean),
            enforcers=list(draft.enforcers),
        )

    def _files(
        self,
        settings: RulesConfig,
        draft: RuleDraft,
        definition: RuleDefinition,
        entry: RuleEntry,
    ) -> Tuple[Dict[Path, str], str]:
        """Render every file of the new rule.

        Args:
            settings (RulesConfig): The settings of the rules.
            draft (RuleDraft): The draft.
            definition (RuleDefinition): The rule file.
            entry (RuleEntry): The index entry.

        Returns:
            Tuple[Dict[Path, str], str]: The text of each file by path, in the order they are written, and the
                text of the index entry.
        """
        folder = self.project_path(settings.pages_dir)
        index_path = self.project_path(settings.index_path)
        page_path = self.pages.page_path(folder, entry.id)
        link = self.index.link(index_path, page_path)
        page = RulePage(id=entry.id, title=entry.title, rule=draft.statement, why=draft.why, check=draft.check)
        registry_path = self.project_path(settings.registry_path)
        known = self.registry.load(registry_path)
        added = RuleEnforcement(rule_id=entry.id, enforcers=list(draft.enforcers))
        registry = EnforcementRegistry(rules=[*known.without_rule(entry.id).rules, added])
        files: Dict[Path, str] = {
            page_path: self.pages.render_page(page),
            self.pages.definition_path(folder, entry.id): self.pages.render_definition(definition),
            self.project_path(definition.examples.broken): draft.broken.text,
            self.project_path(definition.examples.clean): draft.clean.text,
            index_path: self.index.append_text(index_path, entry, link),
            registry_path: self.registry.render(registry),
        }
        self.logger.debug("Rendered %d files for %s.", len(files), entry.id)
        return files, self.index.render_entry(entry, link)

    def _show_gaps(self, findings: List[RuleFinding]) -> None:
        """Print the findings of a saved rule that does not check.

        Args:
            findings (List[RuleFinding]): The findings.
        """
        for finding in findings:
            words = finding.kind.words
            self.console.line(LineKind.FAILED, f"{words}: {finding.subject}" if finding.subject else words)
        self.logger.warning("The saved rule has %d findings, so it is given back.", len(findings))

    async def _prove(
        self, settings: RulesConfig, draft: RuleDraft, entry: RuleEntry, definition: RuleDefinition
    ) -> List[RuleFinding]:
        """Prove each provable enforcer on the two examples, in a temporary folder.

        Args:
            settings (RulesConfig): The settings of the rules.
            draft (RuleDraft): The draft, whose examples are written in the folder.
            entry (RuleEntry): The index entry of the new rule.
            definition (RuleDefinition): The rule file, with the examples' paths.

        Returns:
            List[RuleFinding]: The findings, none when the rule proves itself.
        """
        if all(enforcer.kind.is_reading for enforcer in definition.enforcers):
            self.logger.warning("The rule %s is enforced by a reading only.", entry.id)
            return [RuleFinding(kind=FindingKind.READING_ONLY, rule_id=entry.id)]
        stage = RuleDraftStage(self.root)
        try:
            folder = stage.build(
                {definition.examples.broken: draft.broken.text, definition.examples.clean: draft.clean.text}
            )
            report = RuleReport(entries=[entry], registry_path=settings.registry_path, definitions=[definition])
            proved = await self.enforcer.prove(folder, settings, report)
        finally:
            stage.discard()
        self.logger.info("Proved %s with %d findings.", entry.id, len(proved.findings))
        return proved.findings

    async def _backlog(self, settings: RulesConfig, draft: RuleDraft) -> Tuple[bool, List[str]]:
        """Find the files in the scope and those that break the rule.

        Args:
            settings (RulesConfig): The settings of the rules.
            draft (RuleDraft): The draft.

        Returns:
            Tuple[bool, List[str]]: Whether the scope covers a file the project has, and the files that break
                the rule, maybe none.
        """
        covered = await self.backlog.files(settings, draft.scope)
        if not covered:
            self.logger.debug("The scope covers no file.")
            return False, []
        broken = await self.backlog.find(list(draft.enforcers), covered)
        self.logger.info("The scope covers %d files, %d of them break the rule.", len(covered), len(broken))
        return True, broken

    async def _verify(self, settings: RulesConfig, rule_id: str) -> List[RuleFinding]:
        """Check and prove the saved rule in the project.

        Args:
            settings (RulesConfig): The settings of the rules.
            rule_id (str): The ID of the saved rule.

        Returns:
            List[RuleFinding]: The findings, none when the saved rule checks and proves itself.
        """
        report = self.check.inspect(settings, rule_id)
        report = await self.enforcer.prove(self.root, settings, report)
        self.logger.info("Checked the saved rule %s: %d findings.", rule_id, len(report.findings))
        return report.findings

    async def _save(self, settings: RulesConfig, rule_id: str, files: Dict[Path, str]) -> List[RuleFinding]:
        """Write the files, then check the saved rule, giving everything back when it fails.

        Args:
            settings (RulesConfig): The settings of the rules.
            rule_id (str): The ID of the new rule.
            files (Dict[Path, str]): The text of each file, by path.

        Returns:
            List[RuleFinding]: The findings of the saved rule, empty when it was kept.

        Raises:
            SEError: When a file cannot be written or the saved rule cannot be checked, after every file is given back.
            OSError: When a file cannot be written, after every file is given back.
        """
        write = RuleDraftWrite(self.text)
        write.apply(files)
        try:
            findings = await self._verify(settings, rule_id)
        except (SEError, OSError):
            self.logger.error("The saved rule %s cannot be checked, so it is given back.", rule_id)
            write.undo()
            raise
        if findings:
            write.undo()
        return findings

    ############################
    # Publicly Exposed Methods #
    ############################

    async def add_draft(self, draft: Path, assume_yes: bool = False) -> ExitCode:
        """Prove a drafted rule, preview it, ask, and save it.

        Args:
            draft (Path): The YAML draft of the rule.
            assume_yes (bool): Whether the person already said yes, with ``--yes``.

        Returns:
            ExitCode: ``SUCCESS`` once the rule is saved, ``FAILURE`` when it does not prove itself, the person
                declines, there is no terminal to ask, or the saved rule has a finding.

        Raises:
            SERuleDraftAgentConfirmationError: When an agent passes ``--yes``.
            SERuleConfigRefusedError: When ``harness.yaml`` cannot be used.
            SERuleModuleOffError: When the rules module is off.
            SERuleDraftUnreadableError: When the draft cannot be read.
            SERuleStatementTooLongError: When the statement has too many lines.
            SERuleEnforcerPathMissingError: When an enforcer names a path that is not in the project.
            SERulePageExistsError: When a file of the new rule exists.
            SEError: When a file cannot be read, written or checked, every file being given back.
        """
        if assume_yes and self._by_agent():
            self.logger.error("An agent passed --yes.")
            raise SERuleDraftAgentConfirmationError(
                "An agent cannot confirm a write for the person.",
                "Show the preview to the person and let them run the command with --yes.",
            )
        settings = self.settings(self.harness())
        rule = self.drafts.read(draft)
        self.index.check_length(rule.statement, settings.statement_lines_max)
        self._require_paths(rule)
        index_path = self.project_path(settings.index_path)
        rule_id = self.index.next_id(self.index.entries(index_path), settings.id_prefix)
        self._require_free(settings, rule_id)
        broken, clean = self._locations(settings, rule_id, rule)
        entry = RuleEntry(id=rule_id, title=rule.title, statement=rule.statement)
        definition = self._definition(rule_id, rule, broken, clean)
        findings = await self._prove(settings, rule, entry, definition)
        if findings:
            self._show_findings(findings, broken, clean)
            return ExitCode.FAILURE
        covered, backlog = await self._backlog(settings, rule)
        severity = RuleSeverity.WARNING if covered else rule.severity
        definition = definition.model_copy(update={"severity": severity, "backlog": backlog})
        files, entry_text = self._files(settings, rule, definition, entry)
        self._show_preview(rule_id, rule, definition, files, entry_text)
        if not self._approved(draft, assume_yes):
            return ExitCode.FAILURE
        gaps = await self._save(settings, rule_id, files)
        if gaps:
            self._show_gaps(gaps)
            return ExitCode.FAILURE
        self.console.line(LineKind.DONE, f"Saved {rule_id}: {rule.title}.")
        self.console.line(LineKind.NEXT_STEP, self.NEXT_STEP)
        self.logger.info("Saved the rule %s.", rule_id)
        return ExitCode.SUCCESS

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Set, Tuple

# First-party imports
from hscaffold.core.file.text.rule.text import RuleText
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.model.module.rule.registry.registry import EnforcementRegistry
from hscaffold.model.module.rule.report.report import RuleReport
from hscaffold.module.rule.enforcer.registry.file import EnforcementRegistryFile
from hscaffold.module.rule.exception import SERuleDefinitionUnreadableError, SERuleUnknownError
from hscaffold.module.rule.index.index import RuleIndexFile
from hscaffold.module.rule.index.page.definition.file import RuleDefinitionFile
from hscaffold.module.rule.index.page.page import RulePageFile


class RuleCheck:
    """The check that every rule has a page and an enforcer that is not only an agent's reading.

    Attributes:
        index (RuleIndexFile): The reader of the index.
        pages (RulePageFile): The reader of the pages.
        registry (EnforcementRegistryFile): The reader of the enforcement registry.
        text (RuleText): The reader of the files.
        definitions (RuleDefinitionFile): The reader of the rule files.
        logger (Logger): The logger of the class.

    Notes:
        - A rule of today's format with no rule file gets a question, never a finding.
        - **It reads files only**: no enforcer runs and nothing is written.
        - Each file is read once per run, so that 200 rules stay fast.
        - **No rule text is logged**, only paths, IDs and counts.
    """

    def __init__(
        self,
        index: Optional[RuleIndexFile] = None,
        pages: Optional[RulePageFile] = None,
        registry: Optional[EnforcementRegistryFile] = None,
        text: Optional[RuleText] = None,
        definitions: Optional[RuleDefinitionFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            index (Optional[RuleIndexFile]): The index reader, a new one when ``None``.
            pages (Optional[RulePageFile]): The page reader, a new one when ``None``.
            registry (Optional[EnforcementRegistryFile]): The registry reader, a new one when ``None``.
            text (Optional[RuleText]): The file reader, a new one when ``None``.
            definitions (Optional[RuleDefinitionFile]): The rule file reader, one on ``text`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.text = text if text else RuleText()
        self.index = index if index else RuleIndexFile(self.text)
        self.pages = pages if pages else RulePageFile(self.text)
        self.registry = registry if registry else EnforcementRegistryFile(self.text)
        self.definitions = definitions if definitions else RuleDefinitionFile(self.text)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _page_findings(
        self, entry: RuleEntry, root: Path, settings: RulesConfig, listed: Set[str]
    ) -> List[RuleFinding]:
        """Find the gaps of the page of one rule.

        Args:
            entry (RuleEntry): The rule.
            root (Path): The project root.
            settings (RulesConfig): The settings of the rules.
            listed (Set[str]): The IDs of the pages that exist.

        Returns:
            List[RuleFinding]: The missing page, or its missing parts.
        """
        page = self.pages.page_path(root.joinpath(*settings.pages_dir.split("/")), entry.id)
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
        self, entry: RuleEntry, root: Path, settings: RulesConfig
    ) -> Tuple[List[RuleFinding], List[RuleFinding], Optional[RuleDefinition]]:
        """Read the rule file of one rule.

        Args:
            entry (RuleEntry): The rule.
            root (Path): The project root.
            settings (RulesConfig): The settings of the rules.

        Returns:
            Tuple[List[RuleFinding], List[RuleFinding], Optional[RuleDefinition]]: The findings, the questions and
                the definition, which is ``None`` when the file is missing or invalid.
        """
        relative = f"{settings.pages_dir}/{entry.id}{self.definitions.SUFFIX}"
        path = self.definitions.definition_path(root.joinpath(*settings.pages_dir.split("/")), entry.id)
        try:
            definition = self.definitions.read(path)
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
            if item and not root.joinpath(*item.split("/")).exists()
        ]
        return findings, [], definition

    def _enforcer_findings(
        self,
        entry: RuleEntry,
        root: Path,
        settings: RulesConfig,
        registry: EnforcementRegistry,
        extra: List[Enforcer],
        invalid: bool = False,
    ) -> List[RuleFinding]:
        """Find the gaps of the enforcers of one rule.

        Args:
            entry (RuleEntry): The rule.
            root (Path): The project root.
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
            if item.path is not None and not root.joinpath(*item.path.split("/")).exists()
        ]
        if enforcers and all(item.kind.is_reading for item in enforcers):
            self.logger.warning("The rule %s is enforced by an agent's reading only.", entry.id)
            findings.append(RuleFinding(kind=FindingKind.READING_ONLY, rule_id=entry.id))
        return findings

    def _entry_findings(
        self,
        entry: RuleEntry,
        root: Path,
        settings: RulesConfig,
        listed: Set[str],
        registry: EnforcementRegistry,
        questions: List[RuleFinding],
        definitions: List[RuleDefinition],
    ) -> List[RuleFinding]:
        """Find every gap of one rule, none when it is retired.

        Args:
            entry (RuleEntry): The rule.
            root (Path): The project root.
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
        findings = self._page_findings(entry, root, settings, listed)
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
        gaps, asked, definition = self._definition_findings(entry, root, settings)
        questions.extend(asked)
        if definition is not None:
            definitions.append(definition)
        extra = definition.enforcers if definition is not None else []
        invalid = any(gap.kind is FindingKind.RULE_FILE_INVALID for gap in gaps)
        findings.extend(self._enforcer_findings(entry, root, settings, registry, extra, invalid))
        findings.extend(gaps)
        return findings

    ############################
    # Publicly Exposed Methods #
    ############################

    def inspect(self, root: Path, settings: RulesConfig, only: Optional[str] = None) -> RuleReport:
        """Check the rules of a project.

        Args:
            root (Path): The project root.
            settings (RulesConfig): The settings of the rules.
            only (Optional[str]): The one rule to keep, every rule when ``None``.

        Returns:
            RuleReport: The entries read, the gaps found, the questions asked and the rule files read.

        Raises:
            SERuleIndexMalformedError: If the index is malformed.
            SERuleRegistryUnreadableError: If the registry is unreadable.
            SERuleUnknownError: If ``only`` names no rule of the index.
        """
        entries = self.index.entries(root.joinpath(*settings.index_path.split("/")))
        page_ids = self.pages.ids(root.joinpath(*settings.pages_dir.split("/")))
        registry = self.registry.load(root.joinpath(*settings.registry_path.split("/")))
        listed = set(page_ids)
        known = {entry.id for entry in entries}
        findings: List[RuleFinding] = []
        questions: List[RuleFinding] = []
        definitions: List[RuleDefinition] = []
        for entry in entries:
            findings.extend(self._entry_findings(entry, root, settings, listed, registry, questions, definitions))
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

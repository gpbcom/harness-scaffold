from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Set

# First-party imports
from hscaffold.models.config.rules.rules_config import RulesConfig
from hscaffold.models.rules.entries.entry import RuleEntry
from hscaffold.models.rules.enums import FindingKind
from hscaffold.models.rules.findings.finding import RuleFinding
from hscaffold.models.rules.registries.registry import EnforcementRegistry
from hscaffold.models.rules.reports.report import RuleReport
from hscaffold.modules.rules.exceptions import SERuleUnknownError
from hscaffold.modules.rules.indexes.index_file import RuleIndexFile
from hscaffold.modules.rules.indexes.index_page_file import RulePageFile
from hscaffold.modules.rules.registries.registry_file import EnforcementRegistryFile
from hscaffold.modules.rules.rule_text import RuleText


class RuleCheck:
    """The check that every rule has a page and an enforcer that is not only an agent's reading.

    Attributes:
        index (RuleIndexFile): The reader of the index.
        pages (RulePageFile): The reader of the pages.
        registry (EnforcementRegistryFile): The reader of the enforcement registry.
        text (RuleText): The reader of the files.
        logger (Logger): The logger of the class.

    Notes:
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
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            index (Optional[RuleIndexFile]): The index reader, a new one when ``None``.
            pages (Optional[RulePageFile]): The page reader, a new one when ``None``.
            registry (Optional[EnforcementRegistryFile]): The registry reader, a new one when ``None``.
            text (Optional[RuleText]): The file reader, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.text = text if text else RuleText()
        self.index = index if index else RuleIndexFile(self.text)
        self.pages = pages if pages else RulePageFile(self.text)
        self.registry = registry if registry else EnforcementRegistryFile(self.text)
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

    def _enforcer_findings(
        self, entry: RuleEntry, root: Path, settings: RulesConfig, registry: EnforcementRegistry
    ) -> List[RuleFinding]:
        """Find the gaps of the enforcers of one rule.

        Args:
            entry (RuleEntry): The rule.
            root (Path): The project root.
            settings (RulesConfig): The settings of the rules.
            registry (EnforcementRegistry): The enforcers of every rule.

        Returns:
            List[RuleFinding]: The findings, ``UNENFORCED`` alone when there is no enforcer.
        """
        enforcers = registry.enforcers(entry.id)
        if not enforcers:
            self.logger.warning("The rule %s has no enforcer.", entry.id)
            return [RuleFinding(kind=FindingKind.UNENFORCED, rule_id=entry.id)]
        findings = [
            RuleFinding(
                kind=FindingKind.PATH_NOT_FOUND, rule_id=entry.id, subject=item.path, file=settings.registry_path
            )
            for item in enforcers
            if not root.joinpath(*item.path.split("/")).exists()
        ]
        if all(item.kind.is_reading for item in enforcers):
            self.logger.warning("The rule %s is enforced by an agent's reading only.", entry.id)
            findings.append(RuleFinding(kind=FindingKind.READING_ONLY, rule_id=entry.id))
        return findings

    def _entry_findings(
        self, entry: RuleEntry, root: Path, settings: RulesConfig, listed: Set[str], registry: EnforcementRegistry
    ) -> List[RuleFinding]:
        """Find every gap of one rule, none when it is retired.

        Args:
            entry (RuleEntry): The rule.
            root (Path): The project root.
            settings (RulesConfig): The settings of the rules.
            listed (Set[str]): The IDs of the pages that exist.
            registry (EnforcementRegistry): The enforcers of every rule.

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
        findings.extend(self._enforcer_findings(entry, root, settings, registry))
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
            RuleReport: The entries read and the gaps found.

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
        for entry in entries:
            findings.extend(self._entry_findings(entry, root, settings, listed, registry))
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
        self.logger.info("Checked %d rules and found %d gaps.", len(entries), len(findings))
        return RuleReport(
            entries=entries,
            page_count=len(page_ids),
            registry_path=settings.registry_path,
            registry=registry,
            statement_lines_max=settings.statement_lines_max,
            findings=findings,
        )

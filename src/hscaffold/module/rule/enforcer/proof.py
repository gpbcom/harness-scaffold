from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.model.module.rule.report.report import RuleReport
from hscaffold.module.rule.enforcer.enforcer import EnforcerJudge
from hscaffold.module.rule.exception import SERuleEnforcerRunError


class RuleProof:
    """Proves each rule file on its examples (BR-F7-06).

    Attributes:
        judge (EnforcerJudge): Runs one enforcer on one file.
        logger (Logger): Logger instance.

    Notes:
        - A broken example must fail its enforcer and name itself, and a clean one must pass.
        - A ``review`` or an ``agent`` enforcer is never run (BR-F7-01).
        - **Neither a file's text nor a tool's output is written to a log line.**
    """

    def __init__(self, judge: Optional[EnforcerJudge] = None, logger: Optional[Logger] = None) -> None:
        """Create the proof.

        Args:
            judge (Optional[EnforcerJudge]): The judge, a new one by default.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.judge = judge if judge else EnforcerJudge()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _skipped(self, report: RuleReport, entry: RuleEntry, definition: Optional[RuleDefinition]) -> bool:
        """Tell whether a rule is left out of the proof.

        Args:
            report (RuleReport): The report.
            entry (RuleEntry): The rule's entry.
            definition (Optional[RuleDefinition]): The rule file, if read.

        Returns:
            bool: ``True`` for a retired rule, one with no definition, an invalid file or a missing example.
        """
        if entry.retired or definition is None:
            self.logger.debug("The rule %s is retired or has no rule file.", entry.id)
            return True
        examples = (definition.examples.broken, definition.examples.clean)
        for finding in report.findings_of(entry.id):
            if finding.kind is FindingKind.RULE_FILE_INVALID:
                return True
            if finding.kind is FindingKind.PATH_NOT_FOUND and finding.subject in examples:
                return True
        return False

    def _finding(self, kind: FindingKind, rule_id: str, subject: str, rule_file: str) -> RuleFinding:
        """Build one finding and log it.

        Args:
            kind (FindingKind): The kind of gap.
            rule_id (str): The rule.
            subject (str): What the finding names.
            rule_file (str): The rule file.

        Returns:
            RuleFinding: The finding.
        """
        self.logger.warning("The rule %s does not prove itself: %s.", rule_id, kind.value)
        return RuleFinding(kind=kind, rule_id=rule_id, subject=subject, file=rule_file)

    async def _enforcer(
        self, enforcer: Enforcer, definition: RuleDefinition, root: Path, rule_file: str
    ) -> List[RuleFinding]:
        """Prove one enforcer on the two examples of its rule.

        Args:
            enforcer (Enforcer): The enforcer.
            definition (RuleDefinition): The rule file.
            root (Path): The root of the project.
            rule_file (str): The rule file's path.

        Returns:
            List[RuleFinding]: The findings, none when the enforcer proves itself.
        """
        self.logger.debug("Proving an enforcer of the rule %s.", definition.id)
        found: List[RuleFinding] = []
        broken = definition.examples.broken
        clean = definition.examples.clean
        try:
            outcome = await self.judge.judge(enforcer, root, broken)
            if not outcome.failed or not outcome.names(broken):
                found.append(self._finding(FindingKind.BROKEN_EXAMPLE_PASSES, definition.id, broken, rule_file))
            outcome = await self.judge.judge(enforcer, root, clean)
            if outcome.failed:
                subject = outcome.files[0] if outcome.files else clean
                found.append(self._finding(FindingKind.CLEAN_EXAMPLE_FLAGGED, definition.id, subject, rule_file))
        except SERuleEnforcerRunError:
            found.append(self._finding(FindingKind.ENFORCER_UNRUNNABLE, definition.id, enforcer.what, rule_file))
        return found

    async def _rule(self, root: Path, rule_file: str, definition: RuleDefinition) -> List[RuleFinding]:
        """Prove one rule file.

        Args:
            root (Path): The root of the project.
            rule_file (str): The rule file's path.
            definition (RuleDefinition): The rule file.

        Returns:
            List[RuleFinding]: The findings of the rule.
        """
        provable = definition.provable_enforcers
        found: List[RuleFinding] = []
        if not provable and any(not enforcer.kind.is_reading for enforcer in definition.enforcers):
            found.append(
                self._finding(
                    FindingKind.ENFORCER_UNRUNNABLE, definition.id, "no enforcer runs on the examples", rule_file
                )
            )
        for enforcer in provable:
            found.extend(await self._enforcer(enforcer, definition, root, rule_file))
        if found:
            self.logger.info("The rule %s does not prove itself.", definition.id)
        else:
            self.logger.info("The rule %s proves itself.", definition.id)
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    async def prove(self, root: Path, settings: RulesConfig, report: RuleReport) -> RuleReport:
        """Run each provable enforcer of each rule file on its examples.

        Args:
            root (Path): The root of the project.
            settings (RulesConfig): The configuration of the rules.
            report (RuleReport): The report so far, never changed.

        Returns:
            RuleReport: A copy of the report whose findings are the earlier ones then those of the proof.
        """
        findings = list(report.findings)
        for entry in report.entries:
            definition = report.definition_of(entry.id)
            if definition is None or self._skipped(report, entry, definition):
                self.logger.debug("The rule %s is left out of the proof.", entry.id)
                continue
            rule_file = f"{settings.pages_dir}/{entry.id}.yaml"
            findings.extend(await self._rule(root, rule_file, definition))
        return report.model_copy(update={"findings": findings})

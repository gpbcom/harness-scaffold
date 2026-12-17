from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.model.module.rule.gap.change import GapChange
from hscaffold.model.module.rule.registry.registry import EnforcementRegistry


class GapCheck:
    """The check that a change closes a harness gap: the fix, a test that fails without it, and the rule's enforcers.

    Attributes:
        logger (Logger): The logger of the class.

    Notes:
        - **It reads, runs and writes nothing**: the caller measures which tests pass without the fix.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse(self, kind: FindingKind, subject: str, rule_id: Optional[str] = None) -> RuleFinding:
        """Log one refusal and build its finding.

        Args:
            kind (FindingKind): The kind of refusal.
            subject (str): What the finding names.
            rule_id (Optional[str]): The rule concerned, if any.

        Returns:
            RuleFinding: The finding.
        """
        self.logger.warning("The gap is not closed: %s, %s.", kind.value, subject)
        return RuleFinding(kind=kind, rule_id=rule_id, subject=subject)

    ############################
    # Publicly Exposed Methods #
    ############################

    def review(self, change: GapChange, registry: EnforcementRegistry) -> List[RuleFinding]:
        """Check that a change closes a gap with a fix, a proving test and registered enforcers.

        Args:
            change (GapChange): The change and what was measured about its tests.
            registry (EnforcementRegistry): The enforcers of the rules.

        Returns:
            List[RuleFinding]: The refusals, empty when the change closes the gap.
        """
        findings: List[RuleFinding] = []
        if not change.fix_paths:
            findings.append(self._refuse(FindingKind.FIX_MISSING, "fix"))
        if not change.test_paths:
            findings.append(self._refuse(FindingKind.TEST_MISSING, "test"))
        if not change.rule_ids:
            findings.append(self._refuse(FindingKind.RULE_MISSING, "rule"))
        for path in change.test_paths:
            if path in change.tests_passing_without_fix:
                findings.append(self._refuse(FindingKind.TEST_NOT_PROVING, path))
        if change.test_paths:
            for rule_id in change.rule_ids:
                paths = {enforcer.path for enforcer in registry.enforcers(rule_id)}
                if not paths.intersection(change.test_paths):
                    findings.append(self._refuse(FindingKind.TEST_NOT_REGISTERED, rule_id, rule_id))
        self.logger.info("The gap check found %d refusals.", len(findings))
        return findings

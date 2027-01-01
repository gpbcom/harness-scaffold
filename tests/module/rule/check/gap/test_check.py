from __future__ import annotations

from typing import List, Optional

import pytest

from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.enums import EnforcerKind, FindingKind
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.model.module.rule.gap.change import GapChange
from hscaffold.model.module.rule.registry.enforcement.enforcement import RuleEnforcement
from hscaffold.model.module.rule.registry.registry import EnforcementRegistry
from hscaffold.module.rule.check.gap.gap import GapCheck

NEW_TEST = "tests/rules/test_new_rule.py"
OTHER_TEST = "tests/rules/test_other.py"
FIX = "src/hscaffold/fix.py"


def a_registry(rule_id: str = "R-1", paths: Optional[List[str]] = None) -> EnforcementRegistry:
    chosen = [NEW_TEST] if paths is None else paths
    enforcers = [Enforcer(kind=EnforcerKind.TEST, path=path, what="proves it") for path in chosen]
    return EnforcementRegistry(rules=[RuleEnforcement(rule_id=rule_id, enforcers=enforcers)])


def kinds(findings: List[RuleFinding]) -> List[FindingKind]:
    return [finding.kind for finding in findings]


class TestGapCheck:
    def test_a_complete_change_closes_the_gap(self) -> None:
        change = GapChange(fix_paths=[FIX], test_paths=[NEW_TEST], rule_ids=["R-1"])

        assert GapCheck().review(change, a_registry()) == []

    def test_a_change_without_a_test_is_refused_without_a_registration_finding(self) -> None:
        change = GapChange(fix_paths=[FIX], rule_ids=["R-1"])

        findings = GapCheck().review(change, a_registry())

        assert kinds(findings) == [FindingKind.TEST_MISSING]
        assert findings[0].subject == "test"

    def test_a_test_that_passes_without_the_fix_is_refused_and_named(self) -> None:
        change = GapChange(
            fix_paths=[FIX],
            test_paths=[NEW_TEST],
            rule_ids=["R-1"],
            tests_passing_without_fix=[NEW_TEST],
        )

        findings = GapCheck().review(change, a_registry())

        assert kinds(findings) == [FindingKind.TEST_NOT_PROVING]
        assert findings[0].subject == NEW_TEST

    def test_a_change_without_a_fix_is_refused(self) -> None:
        change = GapChange(test_paths=[NEW_TEST], rule_ids=["R-1"])

        findings = GapCheck().review(change, a_registry())

        assert kinds(findings) == [FindingKind.FIX_MISSING]
        assert findings[0].subject == "fix"

    def test_a_change_without_a_rule_is_refused(self) -> None:
        change = GapChange(fix_paths=[FIX], test_paths=[NEW_TEST])

        findings = GapCheck().review(change, a_registry())

        assert kinds(findings) == [FindingKind.RULE_MISSING]
        assert findings[0].subject == "rule"

    def test_a_rule_whose_enforcers_leave_out_the_new_test_is_refused_and_named(self) -> None:
        change = GapChange(fix_paths=[FIX], test_paths=[NEW_TEST], rule_ids=["R-1"])

        findings = GapCheck().review(change, a_registry(paths=[OTHER_TEST]))

        assert kinds(findings) == [FindingKind.TEST_NOT_REGISTERED]
        assert findings[0].rule_id == "R-1"
        assert findings[0].subject == "R-1"

    def test_a_rule_missing_from_the_registry_is_not_registered(self) -> None:
        change = GapChange(fix_paths=[FIX], test_paths=[NEW_TEST], rule_ids=["R-9"])

        findings = GapCheck().review(change, a_registry())

        assert kinds(findings) == [FindingKind.TEST_NOT_REGISTERED]
        assert findings[0].subject == "R-9"

    @pytest.mark.parametrize(
        ("change", "expected"),
        [
            (
                GapChange(),
                [FindingKind.FIX_MISSING, FindingKind.TEST_MISSING, FindingKind.RULE_MISSING],
            ),
            (
                GapChange(
                    test_paths=[NEW_TEST],
                    rule_ids=["R-2"],
                    tests_passing_without_fix=[NEW_TEST],
                ),
                [
                    FindingKind.FIX_MISSING,
                    FindingKind.TEST_NOT_PROVING,
                    FindingKind.TEST_NOT_REGISTERED,
                ],
            ),
        ],
    )
    def test_the_findings_come_in_the_order_of_the_interface(
        self, change: GapChange, expected: List[FindingKind]
    ) -> None:
        assert kinds(GapCheck().review(change, a_registry())) == expected

    def test_the_review_leaves_the_change_and_the_registry_unchanged(self) -> None:
        change = GapChange(fix_paths=[FIX], test_paths=[NEW_TEST], rule_ids=["R-1", "R-2"])
        registry = a_registry()
        change_before = change.model_copy(deep=True)
        registry_before = registry.model_copy(deep=True)

        GapCheck().review(change, registry)

        assert change == change_before
        assert registry == registry_before

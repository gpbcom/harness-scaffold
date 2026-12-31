from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.rule.enums import EnforcerKind, FindingKind, RuleSeverity


class TestEnums:
    def test_the_enforcer_kinds_have_their_values(self) -> None:
        expected: Dict[str, str] = {
            "AGENT": "agent",
            "CI": "ci",
            "COMMAND": "command",
            "HOOK": "hook",
            "PATTERN": "pattern",
            "REVIEW": "review",
            "SCRIPT": "script",
            "STRUCTURE": "structure",
            "TEST": "test",
            "WORKFLOW": "workflow",
        }

        assert {kind.name: kind.value for kind in EnforcerKind} == expected

    def test_the_finding_kinds_have_their_values(self) -> None:
        expected: Dict[str, str] = {
            "BACKLOG_OPEN": "backlog-open",
            "BROKEN_EXAMPLE_PASSES": "broken-example-passes",
            "BUDGET_CAP_EXCEEDED": "budget-cap-exceeded",
            "BUDGET_FILE_MISSING": "budget-file-missing",
            "BUDGET_FILE_UNREADABLE": "budget-file-unreadable",
            "BUDGET_INDEX_EXCEEDED": "budget-index-exceeded",
            "BUDGET_REASON_MISSING": "budget-reason-missing",
            "BUDGET_SESSION_EXCEEDED": "budget-session-exceeded",
            "CLEAN_EXAMPLE_FLAGGED": "clean-example-flagged",
            "ENFORCER_UNRUNNABLE": "enforcer-unrunnable",
            "ENTRY_UNKNOWN": "entry-unknown",
            "EXAMPLES_MISSING": "examples-missing",
            "FIX_MISSING": "fix-missing",
            "ICON_MISSING": "icon-missing",
            "LESSON_CITATION_UNKNOWN": "lesson-citation-unknown",
            "LESSON_ID_REPEATED": "lesson-id-repeated",
            "LESSON_PAGE_RESHAPED": "lesson-page-reshaped",
            "LESSON_PAGE_UNREADABLE": "lesson-page-unreadable",
            "LESSON_PART_MISSING": "lesson-part-missing",
            "LESSON_PROOF_MISSING": "lesson-proof-missing",
            "PAGE_MISSING": "page-missing",
            "PAGE_PART_MISSING": "page-part-missing",
            "PAGE_UNLISTED": "page-unlisted",
            "PACK_INVALID": "pack-invalid",
            "PATH_NOT_FOUND": "path-not-found",
            "READING_ONLY": "reading-only",
            "RULE_BROKEN": "rule-broken",
            "RULE_FILE_INVALID": "rule-file-invalid",
            "RULE_MISSING": "rule-missing",
            "RULE_OFF_PRESENT": "rule-off-present",
            "STATEMENT_TOO_LONG": "statement-too-long",
            "TEST_MISSING": "test-missing",
            "TEST_NOT_PROVING": "test-not-proving",
            "TEST_NOT_REGISTERED": "test-not-registered",
            "UNENFORCED": "unenforced",
        }

        assert {kind.name: kind.value for kind in FindingKind} == expected

    def test_the_rule_severities_have_their_values(self) -> None:
        assert {severity.name: severity.value for severity in RuleSeverity} == {"ERROR": "error", "WARNING": "warning"}

    def test_an_enforcer_kind_is_built_from_its_value(self) -> None:
        assert EnforcerKind("hook") is EnforcerKind.HOOK

    def test_an_unknown_finding_kind_is_refused(self) -> None:
        with pytest.raises(ValueError, match="not a valid FindingKind"):
            FindingKind("reading_only")

    @pytest.mark.parametrize("kind", list(EnforcerKind))
    def test_only_the_agent_and_review_kinds_are_a_reading(self, kind: EnforcerKind) -> None:
        assert kind.is_reading is (kind in (EnforcerKind.AGENT, EnforcerKind.REVIEW))

    @pytest.mark.parametrize("kind", list(EnforcerKind))
    def test_only_the_command_and_pattern_kinds_need_no_path(self, kind: EnforcerKind) -> None:
        assert kind.needs_path is (kind not in (EnforcerKind.COMMAND, EnforcerKind.PATTERN))

    @pytest.mark.parametrize("kind", list(FindingKind))
    def test_only_the_missing_examples_finding_is_a_question(self, kind: FindingKind) -> None:
        assert kind.is_question is (kind is FindingKind.EXAMPLES_MISSING)

    @pytest.mark.parametrize(
        ("kind", "words"),
        [
            (FindingKind.READING_ONLY, "reading only"),
            (FindingKind.PAGE_PART_MISSING, "page part missing"),
            (FindingKind.TEST_NOT_REGISTERED, "test not registered"),
            (FindingKind.UNENFORCED, "unenforced"),
            (FindingKind.BROKEN_EXAMPLE_PASSES, "broken example passes"),
            (FindingKind.RULE_FILE_INVALID, "rule file invalid"),
            (FindingKind.BUDGET_INDEX_EXCEEDED, "budget index exceeded"),
            (FindingKind.BUDGET_REASON_MISSING, "budget reason missing"),
            (FindingKind.RULE_OFF_PRESENT, "rule off present"),
        ],
    )
    def test_the_words_of_a_finding_kind_replace_each_dash_with_a_space(self, kind: FindingKind, words: str) -> None:
        assert kind.words == words

    def test_the_words_of_the_cap_finding_kind_replace_each_dash_with_a_space(self) -> None:
        assert FindingKind.BUDGET_CAP_EXCEEDED.words == "budget cap exceeded"

    @pytest.mark.parametrize("member", [*EnforcerKind, *FindingKind, *RuleSeverity])
    def test_every_value_is_kebab_case(self, member: StrEnum) -> None:
        assert "_" not in member.value
        assert member.value == member.value.lower()

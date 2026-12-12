from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.models.rules.enums import EnforcerKind, FindingKind


class TestEnums:
    def test_the_enforcer_kinds_have_their_values(self) -> None:
        assert EnforcerKind.AGENT.value == "agent"
        assert EnforcerKind.CI.value == "ci"
        assert EnforcerKind.HOOK.value == "hook"
        assert EnforcerKind.SCRIPT.value == "script"
        assert EnforcerKind.TEST.value == "test"
        assert EnforcerKind.WORKFLOW.value == "workflow"

    def test_the_enforcer_kinds_are_exactly_the_six_of_the_use_case(self) -> None:
        assert {kind.value for kind in EnforcerKind} == {"agent", "ci", "hook", "script", "test", "workflow"}

    def test_the_finding_kinds_have_their_values(self) -> None:
        expected: Dict[str, str] = {
            "ENTRY_UNKNOWN": "entry-unknown",
            "FIX_MISSING": "fix-missing",
            "PAGE_MISSING": "page-missing",
            "PAGE_PART_MISSING": "page-part-missing",
            "PAGE_UNLISTED": "page-unlisted",
            "PATH_NOT_FOUND": "path-not-found",
            "READING_ONLY": "reading-only",
            "RULE_MISSING": "rule-missing",
            "STATEMENT_TOO_LONG": "statement-too-long",
            "TEST_MISSING": "test-missing",
            "TEST_NOT_PROVING": "test-not-proving",
            "TEST_NOT_REGISTERED": "test-not-registered",
            "UNENFORCED": "unenforced",
        }

        assert {kind.name: kind.value for kind in FindingKind} == expected

    def test_an_enforcer_kind_is_built_from_its_value(self) -> None:
        assert EnforcerKind("hook") is EnforcerKind.HOOK

    def test_an_unknown_finding_kind_is_refused(self) -> None:
        with pytest.raises(ValueError, match="not a valid FindingKind"):
            FindingKind("reading_only")

    def test_only_the_agent_kind_is_a_reading(self) -> None:
        assert EnforcerKind.AGENT.is_reading is True

    @pytest.mark.parametrize("kind", [kind for kind in EnforcerKind if kind is not EnforcerKind.AGENT])
    def test_every_other_enforcer_kind_is_not_a_reading(self, kind: EnforcerKind) -> None:
        assert kind.is_reading is False

    @pytest.mark.parametrize(
        ("kind", "words"),
        [
            (FindingKind.READING_ONLY, "reading only"),
            (FindingKind.PAGE_PART_MISSING, "page part missing"),
            (FindingKind.TEST_NOT_REGISTERED, "test not registered"),
            (FindingKind.UNENFORCED, "unenforced"),
        ],
    )
    def test_the_words_of_a_finding_kind_replace_each_dash_with_a_space(self, kind: FindingKind, words: str) -> None:
        assert kind.words == words

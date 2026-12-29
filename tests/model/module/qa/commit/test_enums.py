from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.module.qa.commit.enums import CommitVerdictReason


class TestEnums:
    def test_commit_verdict_reason_has_exactly_seven_members(self) -> None:
        assert {member.name: member.value for member in CommitVerdictReason} == {
            "ABORTED": "aborted",
            "BLOCKED": "blocked",
            "DEGRADED": "degraded",
            "KNOWN_FINDINGS": "known-findings",
            "NEW_FINDING": "new-finding",
            "NOT_SET_UP": "not-set-up",
            "PASS": "pass",
        }

    def test_commit_verdict_reason_is_a_string_enum(self) -> None:
        assert issubclass(CommitVerdictReason, StrEnum)

    def test_commit_verdict_reason_values_are_kebab_case(self) -> None:
        for member in CommitVerdictReason:
            assert member.value == member.value.lower()
            assert "_" not in member.value
            assert " " not in member.value

    def test_commit_verdict_reason_values_are_unique(self) -> None:
        values = [member.value for member in CommitVerdictReason.__members__.values()]
        assert len(values) == len(set(values))

    def test_commit_verdict_reason_is_built_from_its_value(self) -> None:
        assert CommitVerdictReason("not-set-up") is CommitVerdictReason.NOT_SET_UP

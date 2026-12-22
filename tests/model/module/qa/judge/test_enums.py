from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Dict, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.qa.judge.enums import FindingSource, MissionOutcome, RerunOutcome, TriageStatus


class TestEnums:
    @pytest.mark.parametrize(
        ("enum", "members"),
        [
            (FindingSource, {"AGENT": "agent", "SCRIPT": "script"}),
            (
                MissionOutcome,
                {"BLOCKED": "blocked", "FAILED": "failed", "PARTLY": "partly", "SUCCEEDED": "succeeded"},
            ),
            (
                RerunOutcome,
                {"FLAKY": "flaky", "INTERMITTENT": "intermittent", "REAL_FAILURE": "real-failure"},
            ),
            (TriageStatus, {"CLASSIFIED": "classified", "TRIAGE_FAILED": "triage-failed"}),
        ],
    )
    def test_each_enum_has_exactly_its_members_and_values(self, enum: Type[StrEnum], members: Dict[str, str]) -> None:
        assert {member.name: member.value for member in enum} == members

    @pytest.mark.parametrize("enum", [FindingSource, MissionOutcome, RerunOutcome, TriageStatus])
    def test_each_enum_is_a_string_enum(self, enum: Type[StrEnum]) -> None:
        assert issubclass(enum, StrEnum)

    @pytest.mark.parametrize("enum", [FindingSource, MissionOutcome, RerunOutcome, TriageStatus])
    def test_each_value_is_kebab_case(self, enum: Type[StrEnum]) -> None:
        assert all("_" not in member.value for member in enum)

    def test_an_enum_is_built_from_its_value(self) -> None:
        assert RerunOutcome("real-failure") is RerunOutcome.REAL_FAILURE
        assert TriageStatus("triage-failed") is TriageStatus.TRIAGE_FAILED

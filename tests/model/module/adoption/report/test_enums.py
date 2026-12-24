from __future__ import annotations

# First-party imports
from hscaffold.model.module.adoption.report.enums import ReportOutcome


class TestEnums:
    def test_the_report_outcomes_are_kebab_case_values(self) -> None:
        assert {outcome.name: outcome.value for outcome in ReportOutcome} == {
            "FAILED": "failed",
            "INSTALLED": "installed",
            "PARTIAL": "partial",
            "UNCHANGED": "unchanged",
        }

from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.qa.runner.enums import IncidentReason, RunStatus


class TestEnums:
    def test_the_incident_reasons_have_their_values(self) -> None:
        assert IncidentReason.CANARY_FOUND.value == "canary-found"
        assert IncidentReason.CHECKSUM_MISMATCH.value == "checksum-mismatch"
        assert IncidentReason.CODE_FILE.value == "code-file"

    def test_the_run_statuses_have_their_values(self) -> None:
        assert RunStatus.ABORTED_ENV.value == "aborted-env"
        assert RunStatus.ABORTED_ISOLATION.value == "aborted-isolation"
        assert RunStatus.COMPLETED.value == "completed"
        assert RunStatus.RUNNING.value == "running"

    def test_the_enums_have_exactly_their_pinned_members(self) -> None:
        assert sorted(reason.value for reason in IncidentReason) == ["canary-found", "checksum-mismatch", "code-file"]
        assert sorted(status.value for status in RunStatus) == [
            "aborted-env",
            "aborted-isolation",
            "completed",
            "running",
        ]

    def test_a_member_is_built_from_its_value(self) -> None:
        assert RunStatus("aborted-isolation") is RunStatus.ABORTED_ISOLATION
        assert IncidentReason("code-file") is IncidentReason.CODE_FILE

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="paused"):
            RunStatus("paused")
        with pytest.raises(ValueError, match="leak"):
            IncidentReason("leak")

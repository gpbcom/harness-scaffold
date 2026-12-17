from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.gitlab.reader.job import PipelineJobReader
from hscaffold.model.extension.adapter.git.enums import CheckState


def a_job(
    job_id: int,
    name: str,
    status: str = "success",
    finished_at: Optional[str] = None,
    started_at: Optional[str] = None,
    created_at: Optional[str] = "2026-01-01T00:00:00.000Z",
) -> Dict[str, JsonValue]:
    return {
        "id": job_id,
        "name": name,
        "status": status,
        "stage": "test",
        "web_url": f"https://gitlab.example/g/p/-/jobs/{job_id}",
        "created_at": created_at,
        "started_at": started_at,
        "finished_at": finished_at,
    }


class TestPipelineJobReader:
    @pytest.mark.parametrize(
        ("status", "state"),
        [
            ("success", CheckState.SUCCESS),
            ("failed", CheckState.FAILURE),
            ("canceled", CheckState.FAILURE),
            ("created", CheckState.PENDING),
            ("pending", CheckState.PENDING),
            ("running", CheckState.PENDING),
            ("manual", CheckState.PENDING),
            ("scheduled", CheckState.PENDING),
            ("skipped", CheckState.PENDING),
            ("preparing", CheckState.PENDING),
            ("waiting_for_resource", CheckState.PENDING),
        ],
    )
    def test_a_status_family_gives_its_check_state(self, status: str, state: CheckState) -> None:
        assert PipelineJobReader().to_check_state(status) == state

    def test_a_retried_job_keeps_its_highest_id(self) -> None:
        jobs: List[JsonValue] = [a_job(7, "lint", "success"), a_job(3, "lint", "failed")]
        checks = PipelineJobReader().to_checks(jobs)
        assert len(checks) == 1
        assert checks[0].state == CheckState.SUCCESS
        assert checks[0].address == "https://gitlab.example/g/p/-/jobs/7"

    def test_a_retried_job_listed_last_still_wins_by_id(self) -> None:
        jobs: List[JsonValue] = [a_job(7, "lint", "failed"), a_job(9, "lint", "running")]
        checks = PipelineJobReader().to_checks(jobs)
        assert [check.state for check in checks] == [CheckState.PENDING]

    def test_run_at_prefers_finished_at(self) -> None:
        job = a_job(1, "a", finished_at="2026-03-01T10:00:00Z", started_at="2026-03-01T09:00:00Z")
        checks = PipelineJobReader().to_checks([job])
        assert checks[0].run_at == datetime(2026, 3, 1, 10, 0, tzinfo=UTC)

    def test_run_at_falls_back_to_started_at(self) -> None:
        checks = PipelineJobReader().to_checks([a_job(1, "a", started_at="2026-03-01T09:00:00.500Z")])
        assert checks[0].run_at == datetime(2026, 3, 1, 9, 0, 0, 500000, tzinfo=UTC)

    def test_run_at_falls_back_to_created_at(self) -> None:
        checks = PipelineJobReader().to_checks([a_job(1, "a", created_at="2026-02-01T08:00:00Z")])
        assert checks[0].run_at == datetime(2026, 2, 1, 8, 0, tzinfo=UTC)

    def test_run_at_is_none_when_no_date_is_set(self) -> None:
        checks = PipelineJobReader().to_checks([a_job(1, "a", created_at=None)])
        assert checks[0].run_at is None

    def test_checks_are_sorted_by_name(self) -> None:
        jobs: List[JsonValue] = [a_job(1, "test"), a_job(2, "build"), a_job(3, "lint")]
        checks = PipelineJobReader().to_checks(jobs)
        assert [check.name for check in checks] == ["build", "lint", "test"]

    def test_no_job_gives_no_check(self) -> None:
        assert PipelineJobReader().to_checks([]) == []

    def test_a_job_without_an_address_has_none(self) -> None:
        job = a_job(1, "a")
        del job["web_url"]
        assert PipelineJobReader().to_checks([job])[0].address is None

    def test_a_pipeline_becomes_a_workflow_run(self) -> None:
        pipeline: Dict[str, JsonValue] = {
            "id": 4512,
            "status": "failed",
            "web_url": "https://gitlab.example/g/p/-/pipelines/4512",
        }
        run = PipelineJobReader().to_run(pipeline, "ci")
        assert run.id == "4512"
        assert run.workflow == "ci"
        assert run.state == CheckState.FAILURE
        assert run.address == "https://gitlab.example/g/p/-/pipelines/4512"

    def test_a_running_pipeline_without_an_address_is_pending(self) -> None:
        run = PipelineJobReader().to_run({"id": 1, "status": "running"}, "ci")
        assert run.state == CheckState.PENDING
        assert run.address is None

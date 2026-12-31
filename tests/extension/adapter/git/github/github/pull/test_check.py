from __future__ import annotations

# Standard library imports
import asyncio
from typing import Callable, Dict, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.git.enums import CheckState
from tests.extension.adapter.git.github.github.pull.conftest import HostFactory

REPO = "/api/v3/repos/octo/demo"
Exchange = Dict[str, JsonValue]


class TestGitHubCheckStatus:
    def run(self, name: str, conclusion: Optional[str], minute: int) -> Exchange:
        stamp = f"2026-01-01T10:{minute:02d}:00Z"
        return {
            "id": minute,
            "name": name,
            "status": "completed" if conclusion else "in_progress",
            "conclusion": conclusion,
            "started_at": stamp,
            "completed_at": stamp if conclusion else None,
            "html_url": f"https://github.com/octo/demo/runs/{minute}",
        }

    def exchanges(
        self, runs: List[Exchange], statuses: Optional[List[Exchange]] = None, ref: str = "abc123"
    ) -> List[Exchange]:
        return [
            {
                "method": "GET",
                "path": f"{REPO}/commits/{ref}/check-runs",
                "status": 200,
                "body": {"total_count": len(runs), "check_runs": [dict(run) for run in runs]},
            },
            {
                "method": "GET",
                "path": f"{REPO}/commits/{ref}/status",
                "status": 200,
                "body": {"state": "pending", "statuses": [dict(entry) for entry in statuses or []]},
            },
        ]

    @pytest.mark.parametrize(
        ("runs", "expected"),
        [
            ([("success", 1), ("failure", 2)], CheckState.FAILURE),
            ([("failure", 2), ("success", 1)], CheckState.FAILURE),
            ([("failure", 1), ("success", 2)], CheckState.SUCCESS),
            ([("success", 2), ("failure", 1)], CheckState.SUCCESS),
        ],
    )
    def test_a_check_is_judged_by_its_latest_run_only(
        self, host_for: HostFactory, runs: List[Tuple[str, int]], expected: CheckState
    ) -> None:
        recorded = [self.run("build", conclusion, minute) for conclusion, minute in runs]
        adapter, _ = host_for(self.exchanges(recorded, ref="feature/x"))
        result = asyncio.run(adapter.check_status("feature/x"))
        assert isinstance(result, list)
        assert [(check.name, check.state) for check in result] == [("build", expected)]

    def test_statuses_are_merged_in_and_the_checks_sorted_by_name(self, host_for: HostFactory) -> None:
        statuses: List[Exchange] = [
            {
                "context": "ci/legacy",
                "state": "failure",
                "target_url": "https://ci.example/1",
                "updated_at": "2026-01-01T10:05:00Z",
            }
        ]
        runs = [self.run("lint", "success", 1), self.run("build", "success", 2)]
        adapter, _ = host_for(self.exchanges(runs, statuses, ref="feature/x"))
        result = asyncio.run(adapter.check_status("feature/x"))
        assert isinstance(result, list)
        assert [(check.name, check.state) for check in result] == [
            ("build", CheckState.SUCCESS),
            ("ci/legacy", CheckState.FAILURE),
            ("lint", CheckState.SUCCESS),
        ]

    def test_a_pull_request_number_is_read_for_its_head_sha(
        self, host_for: HostFactory, pull_json: Callable[..., Exchange]
    ) -> None:
        read: List[Exchange] = [
            {"method": "GET", "path": f"{REPO}/pulls/7", "status": 200, "body": pull_json(sha="deadbeef")}
        ]
        recorded = [self.run("build", "failure", 1)]
        adapter, replay = host_for(read + self.exchanges(recorded, ref="deadbeef"))
        result = asyncio.run(adapter.check_status("7"))
        assert isinstance(result, list)
        assert [(check.name, check.state) for check in result] == [("build", CheckState.FAILURE)]
        assert replay.requests[0]["path"] == f"{REPO}/pulls/7"
        assert f"{REPO}/commits/deadbeef/check-runs" in [r["path"] for r in replay.requests]
        assert replay.unmatched == []

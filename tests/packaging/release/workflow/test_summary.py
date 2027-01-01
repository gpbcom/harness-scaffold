from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, List, cast

import pytest
import yaml
from pydantic import JsonValue

Data = Dict[str, JsonValue]


class TestReleaseWorkflowSummary:
    WORKFLOW: ClassVar[Path] = Path(__file__).resolve().parents[4] / ".github/workflows/release.yml"
    CHECKOUT: ClassVar[Data] = {"uses": "actions/checkout@v5"}
    SETUP_UV: ClassVar[Data] = {
        "uses": "astral-sh/setup-uv@v6",
        "with": {"python-version": "3.11", "enable-cache": True},
    }
    VERSION: ClassVar[str] = "${{ needs.plan.outputs.version }}"
    OTHER_JOBS: ClassVar[List[str]] = [
        "plan",
        "binaries",
        "pypi",
        "homebrew",
        "winget-scoop",
        "demo",
        "benchmark",
        "site",
        "checksums",
        "verify",
        "manifests",
        "publish-pypi",
        "publish-release",
        "publish-tap",
        "publish-winget",
        "publish-scoop",
        "publish-site",
        "test-site",
        "links",
    ]

    @pytest.fixture
    def jobs(self) -> Dict[str, Data]:
        with self.WORKFLOW.open(encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
        assert isinstance(data, dict)
        return cast(Dict[str, Data], data["jobs"])

    @pytest.fixture
    def summary(self, jobs: Dict[str, Data]) -> Data:
        return jobs["summary"]

    def steps_of(self, job: Data) -> List[Data]:
        return cast(List[Data], job["steps"])

    def named(self, job: Data, name: str) -> Data:
        matches = [step for step in self.steps_of(job) if step.get("name") == name]
        assert len(matches) == 1
        return matches[0]

    def test_the_summary_is_the_last_job(self, jobs: Dict[str, Data]) -> None:
        assert list(jobs) == [*self.OTHER_JOBS, "summary"]

    def test_the_summary_job_has_exactly_its_keys(self, summary: Data) -> None:
        assert sorted(summary) == ["if", "name", "needs", "permissions", "runs-on", "steps", "timeout-minutes"]

    @pytest.mark.parametrize(
        ("key", "expected"),
        [
            ("name", "Summary"),
            ("if", "always()"),
            ("runs-on", "ubuntu-latest"),
            ("timeout-minutes", 5),
            ("permissions", {"contents": "read", "actions": "read"}),
        ],
    )
    def test_each_summary_key_has_its_value(self, summary: Data, key: str, expected: JsonValue) -> None:
        assert summary[key] == expected

    def test_the_summary_waits_for_every_other_job(self, summary: Data) -> None:
        assert summary["needs"] == self.OTHER_JOBS

    def test_the_steps_come_in_order(self, summary: Data) -> None:
        steps = self.steps_of(summary)
        assert steps[:2] == [self.CHECKOUT, self.SETUP_UV]
        assert [step.get("name") for step in steps] == [None, None, "Jobs", "Summary"]

    def test_the_jobs_step_reads_the_run_with_the_token_of_the_run(self, summary: Data) -> None:
        assert self.named(summary, "Jobs")["env"] == {"GH_TOKEN": "${{ github.token }}"}

    @pytest.mark.parametrize(
        "part",
        [
            "gh api --paginate",
            "actions/runs/$GITHUB_RUN_ID/attempts/$GITHUB_RUN_ATTEMPT/jobs",
            "jobs.jsonl",
            "name",
            "conclusion",
            "steps",
        ],
    )
    def test_the_jobs_step_holds_its_parts(self, summary: Data, part: str) -> None:
        assert part in str(self.named(summary, "Jobs")["run"])

    def test_the_summary_step_names_each_channel_from_the_run(self, summary: Data) -> None:
        assert self.named(summary, "Summary") == {
            "name": "Summary",
            "env": {
                "HSCAFFOLD_RELEASE_VERSION": self.VERSION,
                "HSCAFFOLD_PUBLISH": "${{ needs.plan.outputs.publish }}",
                "HSCAFFOLD_TAP_REPOSITORY": "${{ vars.HSCAFFOLD_TAP_REPOSITORY }}",
                "HSCAFFOLD_WINGET_REPOSITORY": "${{ vars.HSCAFFOLD_WINGET_REPOSITORY }}",
                "HSCAFFOLD_SCOOP_REPOSITORY": "${{ vars.HSCAFFOLD_SCOOP_REPOSITORY }}",
                "HSCAFFOLD_NEEDS": "${{ toJSON(needs) }}",
                "HSCAFFOLD_RUN_JOBS": "jobs.jsonl",
            },
            "run": "uv run --locked --no-dev python packaging/release/summary.py",
        }

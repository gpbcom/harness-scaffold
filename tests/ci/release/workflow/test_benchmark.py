from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Set, cast

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from tests.ci.workflows.helpers import jobs, runs


class TestReleaseBenchmarkGate:
    WORKFLOW: ClassVar[str] = "release.yml"
    PUBLISH_IF: ClassVar[str] = "needs.plan.outputs.publish == 'true'"
    BENCHMARK: ClassVar[Dict[str, JsonValue]] = {
        "name": "Check · Benchmark",
        "needs": "plan",
        "runs-on": "ubuntu-latest",
        "timeout-minutes": 10,
        "permissions": {"contents": "read"},
        "steps": [
            {"uses": "actions/checkout@v5"},
            {"uses": "astral-sh/setup-uv@v6", "with": {"python-version": "3.11", "enable-cache": True}},
            {
                "name": "Benchmark",
                "env": {"HSCAFFOLD_RELEASE_VERSION": "${{ needs.plan.outputs.version }}"},
                "run": "uv run --locked pytest tests/ci/release/gate/test_benchmark.py",
            },
        ],
    }

    def needed_by(self, job: str) -> List[str]:
        needs = jobs(self.WORKFLOW)[job].get("needs", [])
        return [needs] if isinstance(needs, str) else cast(List[str], needs)

    def ancestors_of(self, job: str) -> Set[str]:
        found: Set[str] = set()
        pending = self.needed_by(job)
        while pending:
            current = pending.pop()
            if current not in found:
                found.add(current)
                pending.extend(self.needed_by(current))
        return found

    def test_the_benchmark_job_is_as_pinned(self) -> None:
        assert jobs(self.WORKFLOW).get("benchmark") == self.BENCHMARK

    def test_the_benchmark_job_runs_the_gate_test_of_the_released_version(self) -> None:
        assert "benchmark" in jobs(self.WORKFLOW)
        assert "tests/ci/release/gate/test_benchmark.py" in runs(self.WORKFLOW, "benchmark")

    def test_the_benchmark_is_checked_on_a_dry_run_and_on_a_test_tag(self) -> None:
        every = jobs(self.WORKFLOW)
        assert "benchmark" in every
        assert "if" not in every["benchmark"]

    def test_pypi_waits_for_the_screencast_and_the_benchmark(self) -> None:
        assert jobs(self.WORKFLOW)["publish-pypi"]["needs"] == [
            "plan",
            "verify",
            "manifests",
            "homebrew",
            "winget-scoop",
            "demo",
            "benchmark",
        ]

    def test_the_test_site_waits_for_the_benchmark(self) -> None:
        assert jobs(self.WORKFLOW)["test-site"]["needs"] == ["plan", "site", "benchmark"]

    @pytest.mark.parametrize(
        "job",
        [
            "publish-pypi",
            "publish-release",
            "publish-tap",
            "publish-winget",
            "publish-scoop",
            "publish-site",
            "links",
        ],
    )
    def test_a_job_that_publishes_comes_after_the_benchmark(self, job: str) -> None:
        assert job in jobs(self.WORKFLOW)
        assert "benchmark" in self.ancestors_of(job)

    def test_no_job_that_runs_when_publishing_skips_the_benchmark(self) -> None:
        guarded = [job for job, body in jobs(self.WORKFLOW).items() if body.get("if") == self.PUBLISH_IF]

        assert guarded
        assert [job for job in guarded if "benchmark" not in self.ancestors_of(job)] == []

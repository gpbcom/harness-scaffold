from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.ci.workflows.helpers import jobs, runs, steps


class TestReleasePublishedLinks:
    WORKFLOW: ClassVar[str] = "release.yml"
    LINKS: ClassVar[Dict[str, JsonValue]] = {
        "name": "Check · Published links",
        "needs": ["plan", "publish-release", "publish-site"],
        "if": "needs.plan.outputs.publish == 'true'",
        "runs-on": "ubuntu-latest",
        "timeout-minutes": 10,
        "permissions": {"contents": "read"},
        "steps": [
            {"uses": "actions/checkout@v5"},
            {"uses": "astral-sh/setup-uv@v6", "with": {"python-version": "3.11", "enable-cache": True}},
            {
                "name": "Links",
                "env": {"HSCAFFOLD_RELEASE_PUBLISHED": "true"},
                "run": "uv run --locked pytest tests/ci/release/gate/test_published.py",
            },
        ],
    }

    def links(self) -> Dict[str, JsonValue]:
        every = jobs(self.WORKFLOW)
        assert "links" in every
        return every["links"]

    def test_the_links_job_is_as_pinned(self) -> None:
        assert self.links() == self.LINKS

    def test_the_links_are_checked_after_the_release_and_the_site_are_published(self) -> None:
        assert self.links()["needs"] == ["plan", "publish-release", "publish-site"]

    def test_the_links_are_checked_only_when_the_run_publishes(self) -> None:
        assert self.links()["if"] == "needs.plan.outputs.publish == 'true'"

    def test_the_links_job_runs_the_gate_test_on_the_published_release(self) -> None:
        self.links()

        assert "tests/ci/release/gate/test_published.py" in runs(self.WORKFLOW, "links")
        assert {"HSCAFFOLD_RELEASE_PUBLISHED": "true"} in [step.get("env") for step in steps(self.WORKFLOW, "links")]

    def test_the_summary_waits_for_the_links(self) -> None:
        needs = jobs(self.WORKFLOW)["summary"]["needs"]

        assert isinstance(needs, list)
        assert "links" in needs

from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, List, cast

import pytest
import yaml
from pydantic import JsonValue

Data = Dict[str, JsonValue]


class TestReleaseWorkflowPublish:
    WORKFLOW: ClassVar[Path] = Path(__file__).resolve().parents[4] / ".github/workflows/release.yml"
    CHECKOUT: ClassVar[Data] = {"uses": "actions/checkout@v5"}
    SETUP_UV: ClassVar[Data] = {
        "uses": "astral-sh/setup-uv@v6",
        "with": {"python-version": "3.11", "enable-cache": True},
    }
    VERSION: ClassVar[str] = "${{ needs.plan.outputs.version }}"
    TAG: ClassVar[str] = "${{ needs.plan.outputs.tag }}"
    PUBLISH_IF: ClassVar[str] = "needs.plan.outputs.publish == 'true'"
    PUBLISH_JOBS: ClassVar[List[str]] = [
        "publish-pypi",
        "publish-release",
        "publish-tap",
        "publish-winget",
        "publish-scoop",
        "publish-site",
    ]
    PUSH_JOBS: ClassVar[List[str]] = ["publish-tap", "publish-winget", "publish-scoop"]
    PUSH_SETTINGS: ClassVar[Dict[str, Data]] = {
        "publish-tap": {
            "REPOSITORY": "${{ vars.HSCAFFOLD_TAP_REPOSITORY }}",
            "TOKEN": "${{ secrets.HSCAFFOLD_TAP_TOKEN }}",
            "VERSION": VERSION,
            "SOURCE": "build/release-manifests/homebrew",
            "TARGET": "Formula",
        },
        "publish-winget": {
            "REPOSITORY": "${{ vars.HSCAFFOLD_WINGET_REPOSITORY }}",
            "TOKEN": "${{ secrets.HSCAFFOLD_WINGET_TOKEN }}",
            "VERSION": VERSION,
            "SOURCE": "build/release-manifests/winget",
            "TARGET": "manifests/g/Gpbcom/HarnessScaffold/${{ needs.plan.outputs.version }}",
        },
        "publish-scoop": {
            "REPOSITORY": "${{ vars.HSCAFFOLD_SCOOP_REPOSITORY }}",
            "TOKEN": "${{ secrets.HSCAFFOLD_SCOOP_TOKEN }}",
            "VERSION": VERSION,
            "SOURCE": "build/release-manifests/scoop",
            "TARGET": "bucket",
        },
    }
    TEST_SITE_PUSH: ClassVar[Data] = {
        "name": "Push",
        "id": "push",
        "run": "bash packaging/release/push.sh",
        "env": {
            "REPOSITORY": "${{ vars.HSCAFFOLD_PAGES_TEST_REPOSITORY }}",
            "TOKEN": "${{ secrets.HSCAFFOLD_PAGES_TEST_TOKEN }}",
            "VERSION": VERSION,
            "SOURCE": "build/documentation-site",
            "TARGET": "docs",
        },
    }
    DEPLOY_STEPS: ClassVar[List[Data]] = [
        {"name": "Deploy", "id": "deploy", "uses": "actions/deploy-pages@v4"},
        {"name": "State", "id": "state", "run": 'echo "state=published" >> "$GITHUB_OUTPUT"'},
    ]

    @pytest.fixture
    def text(self) -> str:
        return self.WORKFLOW.read_text(encoding="utf-8")

    @pytest.fixture
    def jobs(self) -> Dict[str, Data]:
        with self.WORKFLOW.open(encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
        assert isinstance(data, dict)
        return cast(Dict[str, Data], data["jobs"])

    def steps_of(self, jobs: Dict[str, Data], job: str) -> List[Data]:
        return cast(List[Data], jobs[job]["steps"])

    def named(self, jobs: Dict[str, Data], job: str, name: str) -> Data:
        matches = [step for step in self.steps_of(jobs, job) if step.get("name") == name]
        assert len(matches) == 1
        return matches[0]

    def needed_by(self, jobs: Dict[str, Data], job: str) -> List[str]:
        needs = jobs[job].get("needs", [])
        return [needs] if isinstance(needs, str) else cast(List[str], needs)

    def ancestors_of(self, jobs: Dict[str, Data], job: str) -> List[str]:
        found: List[str] = []
        pending = self.needed_by(jobs, job)
        while pending:
            current = pending.pop()
            if current not in found:
                found.append(current)
                pending.extend(self.needed_by(jobs, current))
        return found

    def test_the_publishing_jobs_come_in_order(self, jobs: Dict[str, Data]) -> None:
        assert [job for job in jobs if job.startswith("publish-")] == self.PUBLISH_JOBS

    @pytest.mark.parametrize("job", PUBLISH_JOBS)
    def test_a_publishing_job_runs_only_when_the_plan_says_to_publish(self, jobs: Dict[str, Data], job: str) -> None:
        assert jobs[job]["if"] == self.PUBLISH_IF

    @pytest.mark.parametrize(
        ("job", "needs"),
        [
            ("publish-pypi", ["plan", "verify", "manifests", "homebrew", "winget-scoop", "demo", "benchmark"]),
            ("publish-release", ["plan", "publish-pypi"]),
            ("publish-tap", ["plan", "publish-release"]),
            ("publish-winget", ["plan", "publish-tap"]),
            ("publish-scoop", ["plan", "publish-winget"]),
            ("publish-site", ["plan", "site", "publish-release"]),
        ],
    )
    def test_each_publishing_job_waits_for_the_one_before_it(
        self, jobs: Dict[str, Data], job: str, needs: List[str]
    ) -> None:
        assert jobs[job]["needs"] == needs

    @pytest.mark.parametrize(
        ("earlier", "later"),
        [
            ("verify", "publish-pypi"),
            ("manifests", "publish-pypi"),
            ("publish-pypi", "publish-release"),
            ("publish-release", "publish-tap"),
            ("publish-tap", "publish-winget"),
            ("publish-winget", "publish-scoop"),
            ("site", "publish-site"),
            ("publish-pypi", "publish-site"),
            ("publish-release", "publish-site"),
        ],
    )
    def test_the_needs_chain_fixes_the_publishing_order(self, jobs: Dict[str, Data], earlier: str, later: str) -> None:
        assert earlier in self.ancestors_of(jobs, later)

    @pytest.mark.parametrize(
        ("job", "keys"),
        [
            (
                "publish-pypi",
                ["environment", "if", "name", "needs", "outputs", "permissions", "runs-on", "steps", "timeout-minutes"],
            ),
            (
                "publish-release",
                ["if", "name", "needs", "outputs", "permissions", "runs-on", "steps", "timeout-minutes"],
            ),
            ("publish-tap", ["if", "name", "needs", "outputs", "permissions", "runs-on", "steps", "timeout-minutes"]),
            (
                "publish-winget",
                ["if", "name", "needs", "outputs", "permissions", "runs-on", "steps", "timeout-minutes"],
            ),
            ("publish-scoop", ["if", "name", "needs", "outputs", "permissions", "runs-on", "steps", "timeout-minutes"]),
            (
                "publish-site",
                ["environment", "if", "name", "needs", "outputs", "permissions", "runs-on", "steps", "timeout-minutes"],
            ),
        ],
    )
    def test_each_publishing_job_has_exactly_its_keys(self, jobs: Dict[str, Data], job: str, keys: List[str]) -> None:
        assert sorted(jobs[job]) == keys

    @pytest.mark.parametrize(
        ("job", "key", "expected"),
        [
            ("publish-pypi", "name", "Publish · PyPI"),
            ("publish-pypi", "timeout-minutes", 15),
            ("publish-pypi", "environment", "pypi"),
            ("publish-pypi", "permissions", {"contents": "read", "id-token": "write"}),
            ("publish-release", "name", "Publish · GitHub release"),
            ("publish-release", "timeout-minutes", 15),
            ("publish-release", "permissions", {"contents": "write"}),
            ("publish-tap", "name", "Publish · Homebrew tap"),
            ("publish-tap", "timeout-minutes", 10),
            ("publish-tap", "permissions", {"contents": "read"}),
            ("publish-winget", "name", "Publish · winget"),
            ("publish-winget", "timeout-minutes", 10),
            ("publish-winget", "permissions", {"contents": "read"}),
            ("publish-scoop", "name", "Publish · Scoop"),
            ("publish-scoop", "timeout-minutes", 10),
            ("publish-scoop", "permissions", {"contents": "read"}),
            ("publish-site", "name", "Publish · Documentation site"),
            ("publish-site", "timeout-minutes", 10),
            ("publish-site", "environment", {"name": "github-pages", "url": "${{ steps.deploy.outputs.page_url }}"}),
            ("publish-site", "permissions", {"pages": "write", "id-token": "write"}),
        ],
    )
    def test_each_publishing_job_key_has_its_value(
        self, jobs: Dict[str, Data], job: str, key: str, expected: JsonValue
    ) -> None:
        assert jobs[job][key] == expected

    @pytest.mark.parametrize("job", PUBLISH_JOBS)
    def test_each_publishing_job_runs_on_ubuntu(self, jobs: Dict[str, Data], job: str) -> None:
        assert jobs[job]["runs-on"] == "ubuntu-latest"

    @pytest.mark.parametrize(
        ("job", "step"),
        [
            ("publish-pypi", "state"),
            ("publish-release", "release"),
            ("publish-tap", "push"),
            ("publish-winget", "push"),
            ("publish-scoop", "push"),
            ("publish-site", "state"),
        ],
    )
    def test_each_publishing_job_exposes_its_state(self, jobs: Dict[str, Data], job: str, step: str) -> None:
        assert jobs[job]["outputs"] == {"state": "${{ steps." + step + ".outputs.state }}"}
        assert [entry.get("id") for entry in self.steps_of(jobs, job)].count(step) == 1

    @pytest.mark.parametrize(
        ("job", "names"),
        [
            ("publish-pypi", [None, None, None, "Exists", "Publish", "State"]),
            ("publish-release", [None, None, None, "Screencast", "Release"]),
            ("publish-tap", [None, None, "Push"]),
            ("publish-winget", [None, None, "Push"]),
            ("publish-scoop", [None, None, "Push"]),
            ("publish-site", ["Deploy", "State"]),
        ],
    )
    def test_the_steps_of_each_publishing_job_come_in_order(
        self, jobs: Dict[str, Data], job: str, names: List[JsonValue]
    ) -> None:
        assert [step.get("name") for step in self.steps_of(jobs, job)] == names

    @pytest.mark.parametrize(
        ("job", "artifact", "path"),
        [
            ("publish-pypi", "pypi-dist", "dist"),
            ("publish-release", "release-checksums", "release"),
        ],
    )
    def test_the_pypi_and_release_jobs_open_with_uv_and_their_artifact(
        self, jobs: Dict[str, Data], job: str, artifact: str, path: str
    ) -> None:
        assert self.steps_of(jobs, job)[:3] == [
            self.CHECKOUT,
            self.SETUP_UV,
            {"uses": "actions/download-artifact@v4", "with": {"name": artifact, "path": path}},
        ]

    @pytest.mark.parametrize("job", PUSH_JOBS)
    def test_each_push_job_opens_with_the_manifests(self, jobs: Dict[str, Data], job: str) -> None:
        assert self.steps_of(jobs, job)[:2] == [
            self.CHECKOUT,
            {
                "uses": "actions/download-artifact@v4",
                "with": {"name": "release-manifests", "path": "build/release-manifests"},
            },
        ]

    def test_the_index_is_asked_whether_the_version_exists(self, jobs: Dict[str, Data]) -> None:
        assert self.named(jobs, "publish-pypi", "Exists") == {
            "name": "Exists",
            "id": "exists",
            "env": {"HSCAFFOLD_PACKAGE_INDEX": "https://pypi.org", "HSCAFFOLD_RELEASE_VERSION": self.VERSION},
            "run": "uv run --locked --no-dev python packaging/pypi/index.py",
        }

    def test_the_package_is_uploaded_only_when_the_version_is_missing(self, jobs: Dict[str, Data]) -> None:
        assert self.named(jobs, "publish-pypi", "Publish") == {
            "name": "Publish",
            "if": "steps.exists.outputs.exists == 'false'",
            "uses": "pypa/gh-action-pypi-publish@release/v1",
            "with": {"packages-dir": "dist"},
        }

    def test_the_pypi_state_step_reads_whether_the_version_existed(self, jobs: Dict[str, Data]) -> None:
        step = self.named(jobs, "publish-pypi", "State")
        assert step["id"] == "state"
        assert step["env"] == {"EXISTS": "${{ steps.exists.outputs.exists }}"}

    @pytest.mark.parametrize("part", ["state=already-published", "state=published", "GITHUB_OUTPUT"])
    def test_the_pypi_state_step_holds_its_parts(self, jobs: Dict[str, Data], part: str) -> None:
        assert part in str(self.named(jobs, "publish-pypi", "State")["run"])

    def test_the_release_step_is_given_the_tag_and_the_attached_list(self, jobs: Dict[str, Data]) -> None:
        step = self.named(jobs, "publish-release", "Release")
        assert step["id"] == "release"
        assert step["env"] == {
            "GH_TOKEN": "${{ github.token }}",
            "TAG": self.TAG,
            "HSCAFFOLD_RELEASE_VERSION": self.VERSION,
            "HSCAFFOLD_RELEASE_FOLDER": "release",
            "HSCAFFOLD_ATTACHED": "attached.txt",
        }

    @pytest.mark.parametrize(
        "part",
        [
            'gh release view "$TAG"',
            'gh release create "$TAG"',
            "--verify-tag",
            "docs/releases/$TAG/RELEASE_NOTES.md",
            "--json assets",
            "> attached.txt",
            "packaging/release/assets.py",
            'gh release upload "$TAG"',
            "for name in hscaffold-demo.mp4 hscaffold-demo.gif; do",
            'grep -qxF "$name" attached.txt',
            'gh release upload "$TAG" "build/demo/$name"',
            "state=published",
            "state=already-published",
            "GITHUB_OUTPUT",
        ],
    )
    def test_the_release_is_created_or_completed(self, jobs: Dict[str, Data], part: str) -> None:
        assert part in str(self.named(jobs, "publish-release", "Release")["run"])

    @pytest.mark.parametrize("job", PUSH_JOBS)
    def test_each_push_runs_the_script_with_its_own_repository_and_token(self, jobs: Dict[str, Data], job: str) -> None:
        assert self.named(jobs, job, "Push") == {
            "name": "Push",
            "id": "push",
            "run": "bash packaging/release/push.sh",
            "env": self.PUSH_SETTINGS[job],
        }

    def test_the_site_is_deployed_to_pages_and_then_reported_published(self, jobs: Dict[str, Data]) -> None:
        assert self.steps_of(jobs, "publish-site") == self.DEPLOY_STEPS

    def test_the_test_site_runs_only_for_the_test_target(self, jobs: Dict[str, Data]) -> None:
        assert jobs["test-site"]["if"] == "needs.plan.outputs.site-target == 'test'"

    def test_the_test_site_job_has_exactly_its_keys(self, jobs: Dict[str, Data]) -> None:
        keys = ["if", "name", "needs", "outputs", "permissions", "runs-on", "steps", "timeout-minutes"]
        assert sorted(jobs["test-site"]) == keys

    @pytest.mark.parametrize(
        ("key", "expected"),
        [
            ("name", "Publish · Test site"),
            ("needs", ["plan", "site", "benchmark"]),
            ("runs-on", "ubuntu-latest"),
            ("timeout-minutes", 10),
            ("permissions", {"contents": "read"}),
            ("outputs", {"state": "${{ steps.push.outputs.state }}"}),
        ],
    )
    def test_each_test_site_key_has_its_value(self, jobs: Dict[str, Data], key: str, expected: JsonValue) -> None:
        assert jobs["test-site"][key] == expected

    def test_the_test_site_job_pushes_the_downloaded_site(self, jobs: Dict[str, Data]) -> None:
        assert self.steps_of(jobs, "test-site") == [
            self.CHECKOUT,
            {
                "uses": "actions/download-artifact@v4",
                "with": {"name": "documentation-site", "path": "build/documentation-site"},
            },
            self.TEST_SITE_PUSH,
        ]

    def test_the_four_push_tokens_are_the_only_secrets(self, text: str) -> None:
        assert text.count("secrets.") == 4

    def test_no_secret_is_written_into_a_command(self, jobs: Dict[str, Data]) -> None:
        runs = [
            str(step["run"])
            for job, body in jobs.items()
            if "steps" in body
            for step in self.steps_of(jobs, job)
            if "run" in step
        ]
        assert runs
        assert [run for run in runs if "${{ secrets." in run] == []

    @pytest.mark.parametrize("forbidden", ["secrets: inherit", "set -x"])
    def test_nothing_hands_on_or_echoes_a_credential(self, text: str, forbidden: str) -> None:
        assert forbidden not in text

    @pytest.mark.parametrize(
        ("permission", "holders"),
        [
            ("id-token", ["pypi", "checksums", "publish-pypi", "publish-site"]),
            ("contents", ["publish-release"]),
            ("pages", ["publish-site"]),
        ],
    )
    def test_only_the_named_jobs_may_write(self, jobs: Dict[str, Data], permission: str, holders: List[str]) -> None:
        writers = [
            job for job, body in jobs.items() if cast(Data, body.get("permissions", {})).get(permission) == "write"
        ]
        assert writers == holders

from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, List, cast

import pytest
import yaml
from pydantic import JsonValue

Data = Dict[str, JsonValue]


class TestReleaseWorkflowBuild:
    WORKFLOW: ClassVar[Path] = Path(__file__).resolve().parents[4] / ".github/workflows/release.yml"
    CHECKOUT: ClassVar[Data] = {"uses": "actions/checkout@v5"}
    SETUP_UV: ClassVar[Data] = {
        "uses": "astral-sh/setup-uv@v6",
        "with": {"python-version": "3.11", "enable-cache": True},
    }
    VERSION: ClassVar[str] = "${{ needs.plan.outputs.version }}"
    URL: ClassVar[str] = (
        "${{ github.server_url }}/${{ github.repository }}/releases/download/${{ needs.plan.outputs.tag }}"
    )
    PLAN_STEP: ClassVar[Data] = {
        "name": "Plan",
        "id": "plan",
        "env": {"HSCAFFOLD_DRY_RUN": "${{ inputs.dry-run }}"},
        "run": "uv run --no-project python packaging/release/plan.py",
    }
    DOWNLOAD: ClassVar[Data] = {
        "uses": "actions/download-artifact@v4",
        "with": {"name": "release-checksums", "path": "release"},
    }
    FORMULA: ClassVar[Data] = {
        "name": "Formula",
        "env": {
            "HSCAFFOLD_RELEASE_VERSION": VERSION,
            "HSCAFFOLD_RELEASE_SUMS": "release/SHA256SUMS",
            "HSCAFFOLD_RELEASE_URL": URL,
            "HSCAFFOLD_FORMULA_FOLDER": "build/release-manifests/homebrew",
        },
        "run": "uv run --locked --no-dev python packaging/homebrew/formula.py",
    }
    WINGET: ClassVar[Data] = {
        "name": "winget",
        "env": {
            "HSCAFFOLD_ARCHIVE_FOLDER": "release",
            "HSCAFFOLD_ARCHIVE_BASE_URL": URL,
            "HSCAFFOLD_WINGET_FOLDER": "build/release-manifests/winget",
            "HSCAFFOLD_RELEASE_VERSION": VERSION,
        },
        "run": "uv run --locked --no-dev python packaging/winget/manifest.py",
    }
    SCOOP: ClassVar[Data] = {
        "name": "Scoop",
        "env": {
            "HSCAFFOLD_ARCHIVE_FOLDER": "release",
            "HSCAFFOLD_ARCHIVE_BASE_URL": URL,
            "HSCAFFOLD_SCOOP_BUCKET": "build/release-manifests/scoop",
            "HSCAFFOLD_RELEASE_VERSION": VERSION,
        },
        "run": "uv run --locked --no-dev python packaging/scoop/manifest.py",
    }
    UPLOAD: ClassVar[Data] = {
        "name": "Upload",
        "uses": "actions/upload-artifact@v4",
        "with": {
            "name": "release-manifests",
            "path": "build/release-manifests",
            "if-no-files-found": "error",
            "retention-days": 7,
        },
    }
    CALLS: ClassVar[Dict[str, Data]] = {
        "binaries": {"needs": "plan", "uses": "./.github/workflows/package-binaries.yml"},
        "pypi": {
            "needs": "plan",
            "uses": "./.github/workflows/package-pypi.yml",
            "with": {"publish": False, "version": VERSION},
            "permissions": {"contents": "read", "id-token": "write"},
        },
        "homebrew": {"needs": "plan", "uses": "./.github/workflows/package-homebrew.yml"},
        "winget-scoop": {"needs": "plan", "uses": "./.github/workflows/package-winget-scoop.yml"},
        "demo": {
            "needs": "plan",
            "uses": "./.github/workflows/demo.yml",
            "permissions": {"contents": "read"},
        },
        "site": {
            "needs": ["plan", "demo"],
            "uses": "./.github/workflows/docs-site.yml",
            "with": {"version": VERSION, "pages": "${{ needs.plan.outputs.publish == 'true' }}", "video": True},
            "permissions": {"contents": "read"},
        },
        "checksums": {
            "needs": ["binaries", "pypi"],
            "uses": "./.github/workflows/package-checksums.yml",
            "permissions": {"contents": "read", "actions": "read", "id-token": "write", "attestations": "write"},
        },
    }

    @pytest.fixture
    def jobs(self) -> Dict[str, Data]:
        data = yaml.safe_load(self.WORKFLOW.read_text(encoding="utf-8"))
        assert isinstance(data, dict)
        return cast(Dict[str, Data], data["jobs"])

    def steps_of(self, jobs: Dict[str, Data], job: str) -> List[Data]:
        return cast(List[Data], jobs[job]["steps"])

    @pytest.mark.parametrize(
        ("job", "keys"),
        [
            ("plan", ["name", "outputs", "runs-on", "steps", "timeout-minutes"]),
            ("manifests", ["name", "needs", "permissions", "runs-on", "steps", "timeout-minutes"]),
        ],
    )
    def test_each_job_has_exactly_its_top_level_keys(self, jobs: Dict[str, Data], job: str, keys: List[str]) -> None:
        assert sorted(jobs[job]) == keys

    @pytest.mark.parametrize(
        ("job", "key", "expected"),
        [
            ("plan", "name", "Plan"),
            ("plan", "runs-on", "ubuntu-latest"),
            ("plan", "timeout-minutes", 5),
            (
                "plan",
                "outputs",
                {
                    "version": "${{ steps.plan.outputs.version }}",
                    "tag": "${{ steps.plan.outputs.tag }}",
                    "publish": "${{ steps.plan.outputs.publish }}",
                    "site-target": "${{ steps.plan.outputs.site-target }}",
                },
            ),
            ("manifests", "name", "Manifests"),
            ("manifests", "needs", ["plan", "checksums"]),
            ("manifests", "runs-on", "ubuntu-latest"),
            ("manifests", "timeout-minutes", 10),
            ("manifests", "permissions", {"contents": "read"}),
        ],
    )
    def test_each_job_key_has_its_value(self, jobs: Dict[str, Data], job: str, key: str, expected: JsonValue) -> None:
        assert jobs[job][key] == expected

    def test_the_plan_job_checks_out_sets_up_uv_and_runs_the_plan(self, jobs: Dict[str, Data]) -> None:
        assert self.steps_of(jobs, "plan") == [self.CHECKOUT, self.SETUP_UV, self.PLAN_STEP]

    @pytest.mark.parametrize("job", ["binaries", "pypi", "homebrew", "winget-scoop", "demo", "site", "checksums"])
    def test_each_call_holds_exactly_its_keys_and_values(self, jobs: Dict[str, Data], job: str) -> None:
        assert jobs[job] == self.CALLS[job]

    def test_the_manifests_job_opens_with_checkout_uv_and_the_checksums(self, jobs: Dict[str, Data]) -> None:
        assert self.steps_of(jobs, "manifests")[:3] == [self.CHECKOUT, self.SETUP_UV, self.DOWNLOAD]

    def test_the_manifests_steps_come_in_order(self, jobs: Dict[str, Data]) -> None:
        names = [step.get("name") for step in self.steps_of(jobs, "manifests")]
        assert names == [None, None, None, "Formula", "winget", "Scoop", "Upload"]

    @pytest.mark.parametrize(
        ("position", "expected"),
        [(3, FORMULA), (4, WINGET), (5, SCOOP), (6, UPLOAD)],
        ids=["formula", "winget", "scoop", "upload"],
    )
    def test_each_manifests_step_is_exact(self, jobs: Dict[str, Data], position: int, expected: Data) -> None:
        assert self.steps_of(jobs, "manifests")[position] == expected

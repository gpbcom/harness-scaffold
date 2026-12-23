from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, List, cast

import pytest
import yaml
from pydantic import JsonValue

Data = Dict[str, JsonValue]


class TestReleaseWorkflowVerify:
    WORKFLOW: ClassVar[Path] = Path(__file__).resolve().parents[4] / ".github/workflows/release.yml"
    CHECKOUT: ClassVar[Data] = {"uses": "actions/checkout@v5"}
    SETUP_UV: ClassVar[Data] = {
        "uses": "astral-sh/setup-uv@v6",
        "with": {"python-version": "3.11", "enable-cache": True},
    }
    VERSION: ClassVar[str] = "${{ needs.plan.outputs.version }}"
    FOLDER: ClassVar[str] = "serve/download/v${{ needs.plan.outputs.version }}"
    INSTALL_DIR: ClassVar[str] = "${{ runner.temp }}/hscaffold-bin"
    INSTALL_ENV: ClassVar[Data] = {
        "HSCAFFOLD_DOWNLOAD_URL": "http://127.0.0.1:8766",
        "HSCAFFOLD_VERSION": VERSION,
        "HSCAFFOLD_INSTALL_DIR": INSTALL_DIR,
    }
    NAMED_STEPS: ClassVar[List[str]] = [
        "Assets",
        "Serve",
        "Install with install.sh",
        "Install with install.ps1",
        "Version",
    ]

    @pytest.fixture
    def job(self) -> Data:
        data = yaml.safe_load(self.WORKFLOW.read_text(encoding="utf-8"))
        assert isinstance(data, dict)
        return cast(Data, cast(Data, data["jobs"])["verify"])

    @pytest.fixture
    def steps(self, job: Data) -> List[Data]:
        return cast(List[Data], job["steps"])

    def named(self, steps: List[Data], name: str) -> Data:
        matches = [step for step in steps if step.get("name") == name]
        assert len(matches) == 1
        return matches[0]

    def test_the_job_has_exactly_its_top_level_keys(self, job: Data) -> None:
        keys = ["defaults", "name", "needs", "permissions", "runs-on", "steps", "strategy", "timeout-minutes"]
        assert sorted(job) == keys

    @pytest.mark.parametrize(
        ("key", "expected"),
        [
            ("name", "Verify · ${{ matrix.os }}"),
            ("needs", ["plan", "checksums"]),
            ("runs-on", "${{ matrix.os }}"),
            ("timeout-minutes", 20),
            ("permissions", {"contents": "read"}),
            (
                "strategy",
                {"fail-fast": False, "matrix": {"os": ["ubuntu-latest", "macos-latest", "windows-latest"]}},
            ),
            ("defaults", {"run": {"shell": "bash"}}),
        ],
    )
    def test_each_job_key_has_its_value(self, job: Data, key: str, expected: JsonValue) -> None:
        assert job[key] == expected

    def test_the_job_opens_with_checkout_uv_and_the_checksums_under_the_served_tag(self, steps: List[Data]) -> None:
        download = {
            "uses": "actions/download-artifact@v4",
            "with": {"name": "release-checksums", "path": self.FOLDER},
        }
        assert steps[:3] == [self.CHECKOUT, self.SETUP_UV, download]

    def test_the_named_steps_come_in_order_after_the_three_unnamed_ones(self, steps: List[Data]) -> None:
        assert [step.get("name") for step in steps] == [None, None, None, *self.NAMED_STEPS]

    def test_the_assets_step_checks_the_served_folder(self, steps: List[Data]) -> None:
        assert self.named(steps, "Assets") == {
            "name": "Assets",
            "env": {"HSCAFFOLD_RELEASE_VERSION": self.VERSION, "HSCAFFOLD_RELEASE_FOLDER": self.FOLDER},
            "run": "uv run --no-project python packaging/release/assets.py",
        }

    @pytest.mark.parametrize(
        "part",
        ["http.server 8766", "--bind 127.0.0.1", "--directory serve", "http://127.0.0.1:8766/", "30"],
    )
    def test_the_serve_step_holds_its_parts(self, steps: List[Data], part: str) -> None:
        assert part in str(self.named(steps, "Serve")["run"])

    @pytest.mark.parametrize(
        ("name", "condition", "shell", "installer"),
        [
            ("Install with install.sh", "runner.os != 'Windows'", None, "sh packaging/install/install.sh"),
            ("Install with install.ps1", "runner.os == 'Windows'", "pwsh", "./packaging/install/install.ps1"),
        ],
    )
    def test_each_system_installs_with_its_own_installer(
        self, steps: List[Data], name: str, condition: str, shell: str, installer: str
    ) -> None:
        step = self.named(steps, name)
        assert step["if"] == condition
        assert step.get("shell") == shell
        assert step["env"] == self.INSTALL_ENV
        assert installer in str(step["run"])

    @pytest.mark.parametrize("name", ["Assets", "Serve", "Version"])
    def test_the_steps_for_every_system_have_no_condition(self, steps: List[Data], name: str) -> None:
        assert "if" not in self.named(steps, name)

    def test_the_version_step_reads_the_version_and_the_install_folder(self, steps: List[Data]) -> None:
        assert self.named(steps, "Version")["env"] == {
            "VERSION": self.VERSION,
            "HSCAFFOLD_INSTALL_DIR": self.INSTALL_DIR,
        }

    @pytest.mark.parametrize(
        "part",
        ["--version", "hscaffold $VERSION", "exit 1", "HSCAFFOLD_INSTALL_DIR", "hscaffold.exe"],
    )
    def test_the_version_step_holds_its_parts(self, steps: List[Data], part: str) -> None:
        assert part in str(self.named(steps, "Version")["run"])

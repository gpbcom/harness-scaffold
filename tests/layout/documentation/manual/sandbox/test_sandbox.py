from __future__ import annotations

# Standard library imports
import shutil
import subprocess
from importlib.metadata import version
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.core.config.git.enums import GitHost
from tests.layout.documentation.manual.sandbox.outcome import SandboxOutcome
from tests.layout.documentation.manual.sandbox.sandbox import ManualSandbox


class TestManualSandbox:
    def test_create_writes_the_sample_and_commits_it_once_on_main(self, tmp_path: Path) -> None:
        sandbox = ManualSandbox(tmp_path).create()
        assert sandbox.root == tmp_path / "demo-project"
        assert sandbox.home.is_dir()
        assert (sandbox.root / "CLAUDE.md").read_bytes() == ManualSandbox.RULES.encode("utf-8")
        log = subprocess.run(
            [str(shutil.which("git")), "log", "--format=%D|%an|%ae|%aI", "--name-only"],
            cwd=sandbox.root,
            env=sandbox.environment(),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        ).stdout.split("\n")
        assert log[0].startswith("HEAD -> main|Manual Tester|manual@example.invalid|2026-01-01T00:00:00")
        assert [line for line in log[1:] if line] == [
            "CLAUDE.md",
            "harness.yaml",
            "pyproject.toml",
            "src/demo/__init__.py",
            "src/demo/greeting.py",
        ]

    def test_the_sample_has_a_harness_yaml_an_offline_command_reads(self, tmp_path: Path) -> None:
        sandbox = ManualSandbox(tmp_path).create()
        path = sandbox.root / "harness.yaml"
        assert path.read_bytes() == ManualSandbox.HARNESS.encode("utf-8")
        config = HarnessConfigFile().load(path)
        assert config.project.name == ManualSandbox.PROJECT_NAME
        assert config.ai_tools == []
        assert config.git.host == GitHost.PLAIN
        outcome = sandbox.run(["spec", "check"])
        assert "docs/specs does not exist" in outcome.output()
        assert "Cannot use harness.yaml" not in outcome.output()

    def test_a_run_sees_no_setting_of_the_caller(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("HSCAFFOLD_SOMETHING", "yes")
        monkeypatch.setenv("FORCE_COLOR", "1")
        monkeypatch.setenv("NO_PROXY", "*")
        sandbox = ManualSandbox(tmp_path)
        environment = sandbox.environment()
        assert [key for key in environment if key.startswith("HSCAFFOLD_")] == ["HSCAFFOLD_GITHUB_TOKEN"]
        assert "FORCE_COLOR" not in environment
        assert "NO_PROXY" not in environment
        assert environment["NO_COLOR"] == "1"
        assert environment["COLUMNS"] == "100"
        assert environment["HOME"] == str(sandbox.home)

    def test_the_version_is_printed_by_the_installed_script(self, tmp_path: Path) -> None:
        outcome = ManualSandbox(tmp_path).create().run(["--version"])
        assert outcome.code == 0
        assert version("harness-scaffold") in outcome.output()

    @pytest.mark.parametrize(
        ("stdout", "stderr", "output"),
        [("out\n", "", "out\n"), ("out\n", "err\n", "out\nerr\n"), ("out", "err", "out\nerr"), ("", "err", "err")],
    )
    def test_the_standard_error_follows_on_a_new_line(self, stdout: str, stderr: str, output: str) -> None:
        assert SandboxOutcome(0, stdout, stderr).output() == output

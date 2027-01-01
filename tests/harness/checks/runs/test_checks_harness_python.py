from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.checks.kinds.python_checks import PythonChecks
from bootstrap_harness.checks.kinds.python_packages import PythonPackages
from bootstrap_harness.checks.ticket_checks import TicketChecks
from tests.harness.checks.recording_commands import RecordingCommands

ENGINE_FILE = "src/hscaffold/core/config/loader.py"


def python_run(root: Path, changed: List[str]) -> Tuple[List[List[str]], List[str]]:
    for name in changed:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text("", encoding="utf-8")
    for folder in ("src", "tests/harness", "tests/ci", "tests/convention"):
        (root / folder).mkdir(parents=True, exist_ok=True)
    runner = RecordingCommands()
    checks = TicketChecks("T9.03", root, runner=runner, repository=root)
    PythonChecks().apply(checks, changed)
    return runner.commands, checks.not_applicable


class TestChecksHarnessPython:
    @pytest.mark.parametrize(
        "changed",
        [
            ".claude/scripts/bootstrap_harness/checks/kinds/python_checks.py",
            ".claude/hooks/some_hook.py",
            ".github/scripts/bootstrap_ci/changes/change_selector.py",
        ],
    )
    def test_a_harness_or_ci_change_runs_ci_s_harness_job_and_the_conventions(
        self, tmp_path: Path, changed: str
    ) -> None:
        commands, _ = python_run(tmp_path, [changed])
        assert ["uv", "run", "ruff", "check", changed] in commands
        assert ["uv", "run", "ruff", "format", "--check", "--force-exclude", changed] in commands
        assert not any("mypy" in command for command in commands)
        options = ["-q", "-n", "2", *PythonPackages.ASSERTIONS_IN_FULL]
        pytests = [command[: command.index("--basetemp")] for command in commands if "--basetemp" in command]
        assert ["uv", "run", "pytest", "tests/harness", *options, "tests/ci"] in pytests
        assert ["uv", "run", "pytest", "tests/convention", *options] in pytests

    def test_a_harness_change_runs_no_engine_mypy_and_no_engine_tests(self, tmp_path: Path) -> None:
        commands, _ = python_run(tmp_path, [".claude/scripts/bootstrap_harness/x.py"])
        assert not any(command[:4] == ["uv", "run", "mypy", "src"] for command in commands)
        assert not any(command[3:4] == ["tests"] for command in commands)

    def test_an_engine_change_runs_none_of_the_harness_commands(self, tmp_path: Path) -> None:
        commands, _ = python_run(tmp_path, [ENGINE_FILE])
        assert ["uv", "run", "ruff", "check", ENGINE_FILE] in commands
        assert not any("--python-version" in command for command in commands)

    def test_a_change_of_both_runs_both_jobs(self, tmp_path: Path) -> None:
        commands, _ = python_run(tmp_path, [ENGINE_FILE, ".claude/scripts/bootstrap_harness/x.py"])
        assert not any("--python-version" in command for command in commands)
        assert ["uv", "run", "mypy", "src", "tests", "--exclude", "^tests/(harness|ci)/"] in commands
        assert ["uv", "run", "ruff", "check", ENGINE_FILE, ".claude/scripts/bootstrap_harness/x.py"] in commands

    def test_a_lock_change_runs_both_jobs(self, tmp_path: Path) -> None:
        commands, _ = python_run(tmp_path, ["uv.lock"])
        assert not any("--python-version" in command for command in commands)
        assert ["uv", "run", "mypy", "src", "tests", "--exclude", "^tests/(harness|ci)/"] in commands

    def test_a_change_with_no_python_file_runs_nothing(self, tmp_path: Path) -> None:
        commands, skipped = python_run(tmp_path, ["docs/specs/ids.json"])
        assert commands == []
        assert skipped == ["python: no Python project file changed"]

    @pytest.mark.parametrize(
        "changed",
        ["AGENT.md", "CLAUDE.md", ".gitignore", ".githooks/pre-commit", ".claude/rules/enforcement.json"],
    )
    def test_a_file_ci_s_harness_job_watches_runs_that_job_python_or_not(self, tmp_path: Path, changed: str) -> None:
        # PR #700 grew AGENT.md: no harness test ran here, and CI's harness job failed on the byte budget (L-216).
        commands, skipped = python_run(tmp_path, [changed])
        options = ["-q", "-n", "2", *PythonPackages.ASSERTIONS_IN_FULL]
        pytests = [command[: command.index("--basetemp")] for command in commands if "--basetemp" in command]
        assert ["uv", "run", "pytest", "tests/harness", *options, "tests/ci"] in pytests
        assert ["uv", "run", "pytest", "tests/convention", *options] in pytests
        assert not any("mypy" in command for command in commands)
        assert "python: no Python project file changed" not in skipped

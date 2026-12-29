from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Set, Tuple

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.checks.kinds.python_checks import PythonChecks
from bootstrap_harness.checks.kinds.python_packages import PythonPackages
from bootstrap_harness.checks.ticket_checks import TicketChecks
from tests.harness.checks.recording_commands import RecordingCommands

SOURCE = "src/hscaffold/core/config/loader.py"
TEST = "tests/core/config/test_loader.py"
# CI's engine job runs ``ruff check .``, ``ruff format --check .``, ``mypy src tests`` (which follows the tests'
# imports into ``packaging/``) and ``pytest tests`` on a change of ``packaging/`` (T9.13).
PACKAGING = "packaging/marketplaces/plugin.py"
PACKAGING_TEST = "tests/packaging/marketplace/test_plugin.py"
# CI's ``ruff format --check .`` formats the Python blocks of Markdown pages too: T9.31's interface page failed it
# after its checks passed (L-200).
PAGE = "docs/technical/interfaces/git-host.md"


def python_run(root: Path, changed: List[str]) -> Tuple[List[List[str]], List[str]]:
    for name in changed:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text("", encoding="utf-8")
    (root / "src").mkdir(exist_ok=True)
    (root / "tests").mkdir(exist_ok=True)
    runner = RecordingCommands()
    checks = TicketChecks("T9.03", root, runner=runner, repository=root)
    PythonChecks().apply(checks, changed)
    return runner.commands, checks.not_applicable


class TestChecksPython:
    def test_an_engine_change_runs_ci_s_engine_job(self, tmp_path: Path) -> None:
        commands, _ = python_run(tmp_path, [SOURCE])
        assert ["uv", "run", "ruff", "check", SOURCE] in commands
        assert ["uv", "run", "ruff", "format", "--check", "--force-exclude", SOURCE] in commands
        assert ["uv", "run", "mypy", "src", "tests", "--exclude", "^tests/(harness|ci)/"] in commands
        assert [
            "uv",
            "run",
            "pytest",
            "tests",
            "-q",
            "-n",
            "2",
            *PythonPackages.ASSERTIONS_IN_FULL,
            "--ignore=tests/harness",
            "--ignore=tests/ci",
        ] in [command[: command.index("--basetemp")] for command in commands if "--basetemp" in command]

    @pytest.mark.parametrize("changed", [PACKAGING, PACKAGING_TEST], ids=["packaging", "packaging-test"])
    def test_a_packaging_change_runs_ci_s_engine_job_on_it(self, tmp_path: Path, changed: str) -> None:
        commands, skipped = python_run(tmp_path, [changed])
        assert ["uv", "run", "ruff", "check", changed] in commands
        assert ["uv", "run", "ruff", "format", "--check", "--force-exclude", changed] in commands
        assert ["uv", "run", "mypy", "src", "tests", "--exclude", "^tests/(harness|ci)/"] in commands
        pytests = [command[: command.index("--basetemp")] for command in commands if "--basetemp" in command]
        assert [cmd[3] for cmd in pytests] == ["tests"]
        assert skipped == []

    def test_an_engine_change_runs_none_of_the_harness_commands(self, tmp_path: Path) -> None:
        commands, _ = python_run(tmp_path, [SOURCE, TEST])
        assert not any("--python-version" in command for command in commands)
        assert not any("tests/harness" in command for command in commands)

    def test_mypy_is_skipped_with_its_reason_when_the_tree_has_no_source_folder(self, tmp_path: Path) -> None:
        root = tmp_path / "empty"
        (root / "tests").mkdir(parents=True)
        (root / TEST).parent.mkdir(parents=True)
        (root / TEST).write_text("", encoding="utf-8")
        runner = RecordingCommands()
        checks = TicketChecks("T9.03", root, runner=runner, repository=root)
        PythonChecks().apply(checks, [TEST])
        assert not any("mypy" in command for command in runner.commands)
        assert any(entry.startswith("mypy: not run") for entry in checks.not_applicable)

    def test_a_change_with_no_python_file_nor_page_runs_nothing(self, tmp_path: Path) -> None:
        commands, skipped = python_run(tmp_path, [".claude/rules/enforcement.json"])
        assert commands == []
        assert skipped == ["python: no Python project file changed"]

    @pytest.mark.parametrize("page", [PAGE, ".claude/rules/tickets.md", "README.md"], ids=["docs", "harness", "root"])
    def test_a_changed_markdown_page_gets_ruff_format_as_ci_formats_its_python_blocks(
        self, tmp_path: Path, page: str
    ) -> None:
        commands, skipped = python_run(tmp_path, [page])
        assert commands == [["uv", "run", "ruff", "format", "--check", "--force-exclude", page]]
        assert skipped == ["python: no Python project file changed"]

    def test_the_python_files_and_the_pages_are_formatted_in_one_check(self, tmp_path: Path) -> None:
        commands, _ = python_run(tmp_path, [SOURCE, PAGE])
        assert ["uv", "run", "ruff", "format", "--check", "--force-exclude", SOURCE, PAGE] in commands
        assert ["uv", "run", "ruff", "check", SOURCE] in commands

    @pytest.mark.parametrize(
        ("changed", "expected"),
        [([SOURCE], {"pytest"}), ([".claude/scripts/tool.py"], {"pytest harness", "pytest conventions"})],
        ids=["engine", "harness"],
    )
    def test_every_pytest_runs_with_the_variables_of_github_actions(
        self, tmp_path: Path, changed: List[str], expected: Set[str]
    ) -> None:
        for folder in ("src", "tests/harness", "tests/ci", "tests/convention"):
            (tmp_path / folder).mkdir(parents=True, exist_ok=True)
        for name in changed:
            (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / name).write_text("", encoding="utf-8")
        runner = RecordingCommands()
        checks = TicketChecks("T9.03", tmp_path, runner=runner, repository=tmp_path)
        PythonChecks().apply(checks, changed)
        pytests = [env for command, env in runner.calls if "pytest" in command]
        assert len(pytests) == len(expected)
        assert all(env == {"CI": "true", "GITHUB_ACTIONS": "true"} for env in pytests)
        assert all(not env for command, env in runner.calls if "pytest" not in command)
